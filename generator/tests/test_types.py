import unittest

from generator.generate import java_type
from generator.model import build_project_model


class TypeTests(unittest.TestCase):
	def test_maps_supported_field_types_to_java_types(self):
		cases = {
			"Long": "Long",
			"String": "String",
			"Integer": "Integer",
			"Double": "Double",
			"Boolean": "Boolean",
			"Date": "LocalDate",
		}

		for model_type, java_type_name in cases.items():
			with self.subTest(model_type=model_type):
				self.assertEqual(java_type(model_type), java_type_name)

				model = {
					"project": {"name": "TypeTest", "package": "com.example.types"},
					"entities": {
						"Sample": {
							"fields": {
								"id": {"type": "Long"},
								"value": {"type": model_type},
							}
						}
					},
				}
				project = build_project_model(model, {})
				entity = project.entities[0]
				value_field = next(field for field in entity.fields if field.name == "value")
				self.assertEqual(value_field.type, model_type)

	def test_rejects_unknown_field_type(self):
		model = {
			"project": {"name": "TypeTest", "package": "com.example.types"},
			"entities": {
				"Sample": {
					"fields": {
						"id": {"type": "Long"},
						"value": {"type": "Float"},
					}
				}
			},
		}

		with self.assertRaisesRegex(ValueError, "Unknown type 'Float'"):
			build_project_model(model, {})


if __name__ == "__main__":
	unittest.main()
