import argparse
import json
import re
from pathlib import Path

import yaml


JAVA_TYPES = {
    "Long": "Long",
    "String": "String",
    "Integer": "Integer",
    "Boolean": "Boolean",
    "Date": "LocalDate",
    "Double": "Double",
}

REST_OPERATIONS = {
    "read": "GetMapping",
    "create": "PostMapping",
    "update": "PutMapping",
    "delete": "DeleteMapping",
}

DEFAULT_OPERATIONS = frozenset({"read", "create", "delete"})


def load_yaml(path):
    with path.open(encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def read_source(path):
    if not path.is_file():
        return ""

    return path.read_text(encoding="utf-8")


def find_field(source, name, java_type):
    pattern = (
        r"((?:@\w+(?:\([^)]*\))?\s*)*)"
        r"private\s+"
        + re.escape(java_type)
        + r"\s+"
        + re.escape(name)
        + r"\s*;"
    )

    return re.search(pattern, source)


def evaluate(model_path, output_path):
    model = load_yaml(model_path)

    usecases_path = model_path.parent / "usecases.yaml"
    usecases = (
        load_yaml(usecases_path)
        if usecases_path.exists()
        else {}
    )

    package = model["project"]["package"]
    package_path = Path(*package.split("."))

    source_path = (
        output_path / "src" / "main" / "java" / package_path
    )

    checks = []

    def check(category, description, passed):
        checks.append({
            "category": category,
            "description": description,
            "passed": bool(passed),
        })

    operations_by_entity = {}

    for usecase in usecases.get("useCases", []):
        operations_by_entity.setdefault(
            usecase["entity"], set()
        ).add(usecase["operation"])

    for entity_name, entity in model["entities"].items():

        entity_path = (
            source_path / "entity" / f"{entity_name}.java"
        )

        source = read_source(entity_path)

        check(
            "entities",
            f"{entity_name}: entity class",
            entity_path.is_file()
            and "@Entity" in source
            and bool(re.search(
                rf"\bclass\s+{re.escape(entity_name)}\b",
                source,
            )),
        )

        for field_name, field in entity["fields"].items():

            java_type = JAVA_TYPES.get(
                field["type"], field["type"]
            )

            match = find_field(
                source, field_name, java_type
            )

            check(
                "attributes",
                f"{entity_name}.{field_name}: {java_type}",
                match is not None,
            )

            annotations = match.group(1) if match else ""

            if field_name == "id":
                check(
                    "identifiers",
                    f"{entity_name}.{field_name}: @Id",
                    "@Id" in annotations,
                )

            if field["type"] == "Date":
                check(
                    "imports",
                    f"{entity_name}: LocalDate import",
                    "import java.time.LocalDate;" in source,
                )

            if field.get("required"):
                check(
                    "validation",
                    f"{entity_name}.{field_name}: @NotNull",
                    "@NotNull" in annotations,
                )

            if field.get("pattern") == "email":
                check(
                    "validation",
                    f"{entity_name}.{field_name}: @Email",
                    "@Email" in annotations,
                )

            for bound in ("min", "max"):
                if bound in field and field["type"] == "String":
                    size = re.search(
                        r"@Size\(([^)]*)\)", annotations
                    )

                    expected = (
                        rf"\b{bound}\s*=\s*"
                        rf"{re.escape(str(field[bound]))}\b"
                    )

                    check(
                        "validation",
                        f"{entity_name}.{field_name}: "
                        f"{bound}={field[bound]}",
                        size is not None
                        and bool(re.search(expected, size.group(1))),
                    )

        for relation in entity.get("relations", []):

            relation_type = relation["type"]
            target = relation["target"]
            field_name = relation["field"]

            java_type = target

            if relation_type in {"OneToMany", "ManyToMany"}:
                java_type = f"List<{target}>"

            match = find_field(
                source, field_name, java_type
            )

            annotations = match.group(1) if match else ""

            check(
                "relationships",
                f"{entity_name}.{field_name}: "
                f"{relation_type} -> {target}",
                match is not None
                and f"@{relation_type}" in annotations,
            )

            if relation_type == "OneToMany":
                expected = (
                    rf'mappedBy\s*=\s*'
                    rf'"{re.escape(relation["mappedBy"])}"'
                )

                check(
                    "relationships",
                    f"{entity_name}.{field_name}: mappedBy",
                    bool(re.search(expected, annotations)),
                )

        for layer, suffix in [
            ("repository", "Repository"),
            ("service", "Service"),
            ("controller", "Controller"),
        ]:
            path = (
                source_path / layer
                / f"{entity_name}{suffix}.java"
            )

            check(
                "architecture",
                f"{entity_name}: {suffix}",
                path.is_file(),
            )

        controller = read_source(
            source_path / "controller"
            / f"{entity_name}Controller.java"
        )

        check(
            "controllers",
            f"{entity_name}: @RestController",
            "@RestController" in controller,
        )

        expected_path = f"/api/{entity_name.lower()}s"

        check(
            "controllers",
            f"{entity_name}: {expected_path}",
            bool(re.search(
                r'@RequestMapping\(\s*"'
                + re.escape(expected_path)
                + r'"\s*\)',
                controller,
            )),
        )

        expected_operations = operations_by_entity.get(
            entity_name, DEFAULT_OPERATIONS
        )

        for operation, annotation in REST_OPERATIONS.items():

            present = bool(re.search(
                rf"@{annotation}\b", controller
            ))

            expected = operation in expected_operations

            check(
                "rest_operations",
                f"{entity_name}: {operation} "
                f"expected={expected}",
                present == expected,
            )

        for operation in expected_operations - REST_OPERATIONS.keys():
            check(
                "rest_operations",
                f"{entity_name}: unsupported operation {operation}",
                False,
            )

    total = len(checks)
    passed = sum(check["passed"] for check in checks)
    failed = total - passed

    categories = {}

    for result in checks:
        category = result["category"]

        stats = categories.setdefault(
            category, {"total": 0, "passed": 0, "failed": 0}
        )

        stats["total"] += 1
        stats["passed" if result["passed"] else "failed"] += 1

    report = {
        "application": model["project"]["name"],
        "checks_total": total,
        "checks_passed": passed,
        "checks_failed": failed,
        "conformance_percent": (
            round(passed / total * 100, 2) if total else 0
        ),
        "status": "SUCCESS" if total and failed == 0 else "FAILURE",
        "categories": categories,
        "violations": [
            result for result in checks
            if not result["passed"]
        ],
        "checks": checks,
    }

    return report


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate generated application conformance"
    )

    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)

    args = parser.parse_args()

    report = evaluate(args.model, args.output)

    report_path = args.output / "generation-report.json"

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(f"Application: {report['application']}")
    print(f"Total checks: {report['checks_total']}")
    print(f"Passed: {report['checks_passed']}")
    print(f"Failed: {report['checks_failed']}")
    print(f"Conformance: {report['conformance_percent']}%")
    print(f"Status: {report['status']}")
    print(f"Report: {report_path}")

    for violation in report["violations"]:
        print(f"FAIL: {violation['description']}")

    return 0 if report["status"] == "SUCCESS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

