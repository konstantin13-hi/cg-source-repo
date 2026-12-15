from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

SCHEMA_DIR = Path(__file__).resolve().parent / "schemas"


class ModelValidationError(ValueError):
	pass


def _format_path(path) -> str:
	result = "$"
	for part in path:
		if isinstance(part, int):
			result += f"[{part}]"
		else:
			result += f".{part}"
	return result


def validate_document(document, schema_name: str) -> None:
	schema_path = SCHEMA_DIR / schema_name
	try:
		schema = yaml.safe_load(schema_path.read_text(encoding="utf-8"))
	except (OSError, yaml.YAMLError) as error:
		raise ModelValidationError(
			f"Unable to load schema '{schema_path}': {error}"
		) from error

	if schema_name.endswith(".json"):
		import json
		try:
			with schema_path.open("r", encoding="utf-8") as file:
				schema = json.load(file)
		except (OSError, json.JSONDecodeError) as error:
			raise ModelValidationError(
				f"Unable to load schema '{schema_path}': {error}"
			) from error

	validator = Draft202012Validator(schema)
	errors = sorted(validator.iter_errors(document), key=lambda item: list(item.path))
	if errors:
		error = errors[0]
		raise ModelValidationError(
			f"{_format_path(error.path)}: {error.message}"
		)


def load_and_validate_yaml(path: Path, schema_name: str):
	try:
		with path.open("r", encoding="utf-8") as file:
			document = yaml.safe_load(file)
	except (OSError, yaml.YAMLError) as error:
		raise ModelValidationError(f"Unable to load '{path}': {error}") from error

	if document is None:
		document = {}

	validate_document(document, schema_name)
	return document


def validate_model_document(document) -> None:
	validate_document(document, "model.schema.json")


def validate_usecases_document(document) -> None:
	validate_document(document, "usecases.schema.json")
