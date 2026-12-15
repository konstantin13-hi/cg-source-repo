import unittest
from pathlib import Path

import yaml

from generator.model import build_project_model
from generator.model_validation import (
	ModelValidationError,
	validate_model_document,
)


class ValidationTests(unittest.TestCase):
	def test_university_model_is_valid(self):
		path = Path(__file__).resolve().parents[2] / "artifacts" / "model.yaml"
		model = yaml.safe_load(path.read_text(encoding="utf-8"))
		validate_model_document(model)
		build_project_model(model, {})

	def test_clinic_model_is_valid(self):
		path = (Path(__file__).resolve().parents[2] / "experiments" / "baseline" /
				"clinic" / "artifacts" / "model.yaml")
		model = yaml.safe_load(path.read_text(encoding="utf-8"))
		validate_model_document(model)

	def test_invalid_model_reports_json_path(self):
		model = {
			"project": {"package": "com.example.test"},
			"entities": {
				"Person": {"fields": {"name": {"type": "Unknown"}}}
			},
		}

		with self.assertRaises(ModelValidationError) as context:
			validate_model_document(model)

		self.assertIn("$.entities.Person.fields", str(context.exception))

	def test_missing_entity_fields_is_rejected(self):
		with self.assertRaises(ModelValidationError):
			validate_model_document({"project": {"package": "x"}, "entities": {}})

	def test_invalid_usecases_are_rejected(self):
		from generator.model_validation import validate_usecases_document

		with self.assertRaises(ModelValidationError) as context:
			validate_usecases_document({
				"useCases": [{"entity": "Student", "operation": "download"}]
			})

		self.assertIn("$.useCases[0].operation", str(context.exception))

	def test_min_greater_than_max_is_rejected(self):
		model = {
			"project": {"package": "com.example.test"},
			"entities": {
				"Person": {
					"fields": {
						"id": {"type": "Long"},
						"name": {"type": "String", "min": 10, "max": 2},
					}
				}
			},
		}

		with self.assertRaises(ValueError) as context:
			build_project_model(model, {})

		self.assertIn("$.entities.Person.fields.name.min", str(context.exception))

	def test_build_rejects_unknown_entity_in_usecases(self):
		model = {
			"project": {"package": "com.example.test"},
			"entities": {"Person": {"fields": {"id": {"type": "Long"}}}},
		}

		with self.assertRaises(ValueError) as context:
			build_project_model(model, {"Missing": {"read"}})

		self.assertIn("$.useCases", str(context.exception))


if __name__ == "__main__":
	unittest.main()
