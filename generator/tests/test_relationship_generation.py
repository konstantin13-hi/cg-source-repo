import tempfile
import unittest
from pathlib import Path

import yaml

from generator.generate import main
from unittest.mock import patch


class RelationshipGenerationTests(unittest.TestCase):
	def test_generates_relation_annotations_from_model(self):
		model = {
			"project": {"name": "RelationshipApp", "package": "com.example.relationship"},
			"entities": {
				"Parent": {
					"fields": {"id": {"type": "Long"}},
					"relations": [{
						"type": "OneToMany",
						"target": "Child",
						"field": "children",
						"mappedBy": "parent",
					}],
				},
				"Child": {
					"fields": {"id": {"type": "Long"}},
					"relations": [{
						"type": "ManyToOne",
						"target": "Parent",
						"field": "parent",
					}],
				},
			},
		}

		with tempfile.TemporaryDirectory() as temporary_directory:
			directory = Path(temporary_directory)
			model_path = directory / "model.yaml"
			output = directory / "generated"
			model_path.write_text(yaml.safe_dump(model, sort_keys=False), encoding="utf-8")

			with patch("sys.argv", ["generate.py", str(model_path), str(output)]):
				main()

			parent_entity = (output / "src/main/java/com/example/relationship/entity/Parent.java").read_text(
				encoding="utf-8"
			)
			child_entity = (output / "src/main/java/com/example/relationship/entity/Child.java").read_text(
				encoding="utf-8"
			)

			self.assertIn('@OneToMany(mappedBy = "parent")', parent_entity)
			self.assertIn("private List<Child> children;", parent_entity)
			self.assertIn("@ManyToOne", child_entity)
			self.assertIn("private Parent parent;", child_entity)


if __name__ == "__main__":
	unittest.main()
