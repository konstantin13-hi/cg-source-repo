import argparse
import sys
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

try:
    from model_validation import (
        ModelValidationError,
        load_and_validate_yaml,
        validate_model_document,
        validate_usecases_document,
    )
except ImportError:
    from .model_validation import (
        ModelValidationError,
        load_and_validate_yaml,
        validate_model_document,
        validate_usecases_document,
    )

ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = ROOT / "templates"

def java_type(t):
    return {
        "Long": "Long",
        "String": "String",
        "Integer": "Integer",
        "Double": "Double",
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

    data = load_and_validate_yaml(usecases_path, "usecases.schema.json")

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
    for usecase in usecases:
        operations_by_entity.setdefault(usecase["entity"], set()).add(
            usecase["operation"]
        )

    return operations_by_entity


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Generate a Java application and optionally a PlantUML diagram."
    )
    parser.add_argument("model_path", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--uml",
        action="store_true",
        help="Treat the input as a PlantUML file instead of YAML.",
    )
    parser.add_argument(
        "--package",
        default="com.example.generated",
        help="Java package for PlantUML input.",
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

            validate_model_document(raw_model)
            usecase_operations = load_usecases(model_path)

        validate_model_document(raw_model)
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
    except (OSError, ValueError, yaml.YAMLError, ModelValidationError) as error:
        print(f"Generation failed: {error}", file=sys.stderr)
        sys.exit(2)

    print(f"Generated application in: {output}")


if __name__ == "__main__":
    main()
