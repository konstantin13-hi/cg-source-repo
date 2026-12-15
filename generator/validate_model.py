import sys
from pathlib import Path

from model_validation import (
    ModelValidationError,
    load_and_validate_yaml,
)

try:
    from model import build_project_model
except ImportError:
    from .model import build_project_model


def main():
    if len(sys.argv) not in (2, 3):
        print("Usage: python validate_model.py artifacts/model.yaml [artifacts/usecases.yaml]")
        return 1

    model_path = Path(sys.argv[1])

    try:
        model = load_and_validate_yaml(model_path, "model.schema.json")

        operations_by_entity = {}
        if len(sys.argv) == 3:
            usecases_path = Path(sys.argv[2])
            usecases = load_and_validate_yaml(
                usecases_path,
                "usecases.schema.json",
            )
            for index, usecase in enumerate(usecases["useCases"]):
                operations_by_entity.setdefault(usecase["entity"], set()).add(
                    usecase["operation"]
                )

        build_project_model(model, operations_by_entity)
    except (ModelValidationError, OSError, ValueError) as error:
        print(f"Model validation failed: {error}", file=sys.stderr)
        return 2

    print("Model validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
