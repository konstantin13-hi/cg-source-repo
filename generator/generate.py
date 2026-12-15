import argparse
import sys
import warnings
from pathlib import Path
import yaml
from jinja2 import Environment, FileSystemLoader

try:
    from model import build_project_model
except ImportError:
    from .model import build_project_model

try:
    from plantuml import parse_plantuml
except ImportError:
    from .plantuml import parse_plantuml

ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = ROOT / "templates"

def java_type(t):
    return {
        "Long": "Long",
        "String": "String",
        "Integer": "Integer",
        "Boolean": "Boolean",
        "Date": "LocalDate",
    }.get(t, t)


def lower_first(s):
    return s[0].lower() + s[1:]


def load_usecases(model_path: Path):
    """Load optional artifacts/usecases.yaml placed next to model.yaml.

    If the file does not exist, the generator keeps the Version 1 behavior
    and generates the default CRUD subset: read, create, delete.
    """
    usecases_path = model_path.parent / "usecases.yaml"
    if not usecases_path.exists():
        return {}

    with open(usecases_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if data is None:
        data = {}
    elif not isinstance(data, dict):
        warnings.warn(
            "usecases.yaml must contain a top-level object; "
            "contents will be skipped",
            UserWarning,
        )
        return {}

    usecases = data.get("useCases", [])
    if usecases is None:
        usecases = []
    elif not isinstance(usecases, list):
        warnings.warn(
            "The 'useCases' field in usecases.yaml must be a list; "
            "contents will be skipped",
            UserWarning,
        )
        return {}

    operations_by_entity = {}
    for index, usecase in enumerate(usecases, start=1):
        if not isinstance(usecase, dict):
            warnings.warn(
                f"useCases[{index}] must be an object; entry skipped",
                UserWarning,
            )
            continue

        entity = usecase.get("entity")
        operation = usecase.get("operation")

        if (
            not isinstance(entity, str)
            or not isinstance(operation, str)
            or not entity
            or not operation
        ):
            warnings.warn(
                f"useCases[{index}] must contain entity and operation; "
                "entry skipped",
                UserWarning,
            )
            continue

        operations_by_entity.setdefault(entity, set()).add(operation)

    return operations_by_entity


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Generuje aplikację Java i opcjonalnie diagram PlantUML."
    )
    parser.add_argument("model_path", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--uml",
        action="store_true",
        help="Traktuj input jako plik PlantUML zamiast YAML.",
    )
    parser.add_argument(
        "--package",
        default="com.example.generated",
        help="Pakiet Java dla wejścia PlantUML.",
    )

    return parser.parse_args()


def main():
    arguments = parse_arguments()
    model_path = arguments.model_path
    output = arguments.output

    try:
        if arguments.uml:
            raw_model = parse_plantuml(
                model_path,
                arguments.package,
            )
            usecase_operations = {}
        else:
            with open(model_path, "r", encoding="utf-8") as f:
                raw_model = yaml.safe_load(f)

            if raw_model is None:
                raw_model = {}

            usecase_operations = load_usecases(model_path)

        project = build_project_model(raw_model, usecase_operations)
        package = project.package
        package_path = Path(*package.split("."))

        env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
        env.filters["java_type"] = java_type
        env.filters["lower_first"] = lower_first

        app_src = output / "src" / "main" / "java" / package_path
        test_src = output / "src" / "test" / "java" / package_path
        resources = output / "src" / "main" / "resources"

        for directory in [
            app_src / "entity",
            app_src / "repository",
            app_src / "service",
            app_src / "controller",
            app_src / "config",
            test_src,
            resources,
        ]:
            directory.mkdir(parents=True, exist_ok=True)

        for name in ["pom.xml", "Dockerfile", "Jenkinsfile", "README.md"]:
            (output / name).write_text(
                env.get_template(name + ".j2").render(
                    model=raw_model,
                    project=project,
                    package=package,
                ),
                encoding="utf-8",
            )

        (resources / "application.properties").write_text(
            env.get_template("application.properties.j2").render(
                model=raw_model,
                project=project,
            ),
            encoding="utf-8",
        )
        (app_src / "Application.java").write_text(
            env.get_template("Application.java.j2").render(package=package),
            encoding="utf-8",
        )
        (app_src / "config" / "SecurityHeadersFilter.java").write_text(
            env.get_template("SecurityHeadersFilter.java.j2").render(
                package=package
            ),
            encoding="utf-8",
        )
        (test_src / "ApplicationTests.java").write_text(
            env.get_template("ApplicationTests.java.j2").render(
                package=package
            ),
            encoding="utf-8",
        )

        for entity in project.entities:
            context = entity.to_template_context(package)

            (app_src / "entity" / f"{entity.name}.java").write_text(
                env.get_template("Entity.java.j2").render(**context),
                encoding="utf-8",
            )
            (app_src / "repository" / f"{entity.name}Repository.java").write_text(
                env.get_template("Repository.java.j2").render(**context),
                encoding="utf-8",
            )
            (app_src / "service" / f"{entity.name}Service.java").write_text(
                env.get_template("Service.java.j2").render(**context),
                encoding="utf-8",
            )
            (app_src / "controller" / f"{entity.name}Controller.java").write_text(
                env.get_template("Controller.java.j2").render(**context),
                encoding="utf-8",
            )
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"Generation failed: {error}", file=sys.stderr)
        sys.exit(2)

    print(f"Generated application in: {output}")


if __name__ == "__main__":
    main()
