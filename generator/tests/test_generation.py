import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import yaml

from generator.generate import main


class GenerationTests(unittest.TestCase):
	def generate(self, model, usecases=None):
		temporary_directory = tempfile.TemporaryDirectory()
		directory = Path(temporary_directory.name)
		model_path = directory / "model.yaml"
		output = directory / "generated"

		model_path.write_text(yaml.safe_dump(model, sort_keys=False), encoding="utf-8")
		if usecases is not None:
			(directory / "usecases.yaml").write_text(
				yaml.safe_dump(usecases, sort_keys=False),
				encoding="utf-8",
			)

		stdout = StringIO()
		stderr = StringIO()
		with patch("sys.argv", ["generate.py", str(model_path), str(output)]):
			with redirect_stdout(stdout), redirect_stderr(stderr):
				main()

		return temporary_directory, output, stdout.getvalue(), stderr.getvalue()

	def valid_model(self):
		return {
			"project": {"name": "UnitTestApp", "package": "com.example.unit"},
			"entities": {
				"Student": {
					"fields": {
						"id": {"type": "Long"},
						"name": {"type": "String", "required": True, "min": 2, "max": 50},
						"email": {"type": "String", "pattern": "email"},
						"active": {"type": "Boolean"},
						"birthday": {"type": "Date"},
						"fee": {"type": "Double"},
					}
				}
			},
		}

	def test_generates_expected_application_structure(self):
		temporary_directory, output, stdout, stderr = self.generate(self.valid_model())
		self.addCleanup(temporary_directory.cleanup)

		self.assertIn("Generated application", stdout)
		self.assertEqual(stderr, "")
		self.assertTrue((output / "pom.xml").is_file())
		self.assertTrue((output / "Dockerfile").is_file())
		self.assertTrue((output / "Jenkinsfile").is_file())
		self.assertTrue((output / "src/main/java/com/example/unit/Application.java").is_file())
		self.assertTrue((output / "src/main/java/com/example/unit/entity/Student.java").is_file())

	def test_generated_entity_contains_supported_field_types_and_constraints(self):
		temporary_directory, output, _, _ = self.generate(self.valid_model())
		self.addCleanup(temporary_directory.cleanup)

		entity = (output / "src/main/java/com/example/unit/entity/Student.java").read_text(
			encoding="utf-8"
		)
		self.assertIn("private Long id;", entity)
		self.assertIn("private String name;", entity)
		self.assertIn("private Boolean active;", entity)
		self.assertIn("private Double fee;", entity)
		self.assertIn("private LocalDate birthday;", entity)
		self.assertIn("@NotNull", entity)
		self.assertIn('@Size(min = 2, max = 50)', entity)
		self.assertIn("@Email", entity)

	def test_use_cases_control_generated_service_and_controller_methods(self):
		usecases = {
			"useCases": [
				{"entity": "Student", "operation": "read"},
				{"entity": "Student", "operation": "delete"},
			]
		}
		temporary_directory, output, _, _ = self.generate(self.valid_model(), usecases)
		self.addCleanup(temporary_directory.cleanup)

		service = (output / "src/main/java/com/example/unit/service/StudentService.java").read_text(
			encoding="utf-8"
		)
		controller = (output / "src/main/java/com/example/unit/controller/StudentController.java").read_text(
			encoding="utf-8"
		)

		self.assertIn("findAll()", service)
		self.assertIn("delete(Long id)", service)
		self.assertNotIn("save(", service)
		self.assertIn("@GetMapping", controller)
		self.assertIn("@DeleteMapping", controller)
		self.assertNotIn("@PostMapping", controller)

	def test_invalid_model_stops_generation(self):
		invalid_model = {
			"project": {"name": "InvalidApp", "package": "com.example.invalid"},
			"entities": {
				"Student": {
					"fields": {
						"id": {"type": "Unknown"},
					}
				}
			},
		}

		with tempfile.TemporaryDirectory() as directory:
			directory = Path(directory)
			model_path = directory / "model.yaml"
			output = directory / "generated"
			model_path.write_text(yaml.safe_dump(invalid_model), encoding="utf-8")

			stderr = StringIO()
			with patch("sys.argv", ["generate.py", str(model_path), str(output)]):
				with redirect_stderr(stderr):
					with self.assertRaises(SystemExit) as context:
						main()

			self.assertEqual(context.exception.code, 2)
			self.assertIn("'Unknown' is not one of", stderr.getvalue())
			self.assertFalse(output.exists())


if __name__ == "__main__":
	unittest.main()
