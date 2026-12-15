import tempfile
import unittest
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from generator.model import build_project_model
from generator.plantuml import parse_plantuml


TEMPLATE_DIR = Path(__file__).resolve().parents[1] / "templates"


def make_model(entities):
	return {
		"project": {"name": "RelationTest", "package": "com.example.test"},
		"entities": entities,
	}


def entity(*relations):
	return {
		"fields": {"id": {"type": "Long"}},
		"relations": list(relations),
	}


class RelationModelTests(unittest.TestCase):
	def test_accepts_all_relation_types(self):
		project = build_project_model(
			make_model({
				"A": entity(
					{"type": "ManyToOne", "target": "B", "field": "manyToOne"},
					{"type": "OneToOne", "target": "B", "field": "oneToOne"},
					{"type": "OneToMany", "target": "B", "field": "oneToMany"},
					{"type": "ManyToMany", "target": "B", "field": "manyToMany"},
				),
				"B": entity(),
			}),
			{},
		)

		self.assertEqual(
			{relation.type for relation in project.entities[0].relations},
			{"ManyToOne", "OneToOne", "OneToMany", "ManyToMany"},
		)

	def test_rejects_unknown_relation_type(self):
		with self.assertRaisesRegex(ValueError, "Unknown relation type"):
			build_project_model(
				make_model({
					"A": entity({"type": "Unknown", "target": "B", "field": "b"}),
					"B": entity(),
				}),
				{},
			)

	def test_rejects_missing_relation_target(self):
		with self.assertRaisesRegex(ValueError, "non-existing"):
			build_project_model(
				make_model({
					"A": entity({"type": "ManyToOne", "target": "Missing", "field": "item"}),
				}),
				{},
			)

	def test_rejects_relation_field_collisions(self):
		with self.assertRaisesRegex(ValueError, "conflicts"):
			build_project_model(
				make_model({
					"A": {
						"fields": {"id": {"type": "Long"}, "item": {"type": "String"}},
						"relations": [{"type": "ManyToOne", "target": "B", "field": "item"}],
					},
					"B": entity(),
				}),
				{},
			)

	def test_validates_mapped_by_against_owning_relation(self):
		project = build_project_model(
			make_model({
				"Parent": entity({
					"type": "OneToMany",
					"target": "Child",
					"field": "children",
					"mappedBy": "parent",
				}),
				"Child": entity({
					"type": "ManyToOne",
					"target": "Parent",
					"field": "parent",
				}),
			}),
			{},
		)
		self.assertEqual(project.entities[0].relations[0].mapped_by, "parent")

	def test_rejects_missing_mapped_by_field(self):
		with self.assertRaisesRegex(ValueError, "does not identify a field"):
			build_project_model(
				make_model({
					"Parent": entity({
						"type": "OneToMany",
						"target": "Child",
						"field": "children",
						"mappedBy": "missing",
					}),
					"Child": entity(),
				}),
				{},
			)

	def test_rejects_incompatible_mapped_by_type(self):
		with self.assertRaisesRegex(ValueError, "cannot map a relationship of type"):
			build_project_model(
				make_model({
					"A": entity({
						"type": "OneToMany",
						"target": "B",
						"field": "items",
						"mappedBy": "a",
					}),
					"B": entity({
						"type": "ManyToMany",
						"target": "A",
						"field": "a",
					}),
				}),
				{},
			)

	def test_rejects_mapped_by_on_many_to_one(self):
		with self.assertRaisesRegex(ValueError, "cannot use mappedBy"):
			build_project_model(
				make_model({
					"A": entity({
						"type": "ManyToOne",
						"target": "B",
						"field": "b",
						"mappedBy": "a",
					}),
					"B": entity(),
				}),
				{},
			)


class PlantUmlRelationTests(unittest.TestCase):
	def parse(self, relation_line):
		source = f"""@startuml
class Student {{
  Long id
}}
class Course {{
  Long id
}}
{relation_line}
@enduml
"""
		with tempfile.TemporaryDirectory() as directory:
			path = Path(directory) / "domain.puml"
			path.write_text(source, encoding="utf-8")
			return parse_plantuml(path, "com.example.test")

	def test_parses_multiplicity_and_generates_both_ends(self):
		model = self.parse('Student "0..*" -- "1" Course : course')
		student_relation = model["entities"]["Student"]["relations"][0]
		course_relation = model["entities"]["Course"]["relations"][0]
		build_project_model(model, {})

		self.assertEqual(student_relation["type"], "ManyToOne")
		self.assertEqual(student_relation["field"], "course")
		self.assertEqual(course_relation["type"], "OneToMany")
		self.assertEqual(course_relation["mappedBy"], "course")

	def test_maps_each_supported_cardinality_to_compatible_relations(self):
		cases = (
			(
				'Student "1" -- "0..*" Course : courses',
				"OneToMany",
				"ManyToOne",
				'@OneToMany(mappedBy = "student")',
				"@ManyToOne",
			),
			(
				'Student "0..*" -- "1" Course : course',
				"ManyToOne",
				"OneToMany",
				"@ManyToOne",
				'@OneToMany(mappedBy = "course")',
			),
			(
				'Student "0..*" -- "1..*" Course : courses',
				"ManyToMany",
				"ManyToMany",
				"@ManyToMany",
				'@ManyToMany(mappedBy = "courses")',
			),
			(
				'Student "0..1" -- "1" Course : course',
				"OneToOne",
				"OneToOne",
				"@OneToOne",
				'@OneToOne(mappedBy = "course")',
			),
		)
		environment = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
		environment.filters["java_type"] = lambda value: value
		for relation_line, student_type, course_type, student_annotation, course_annotation in cases:
			with self.subTest(relation_line=relation_line):
				project = build_project_model(self.parse(relation_line), {})
				generated = {
					entity.name: environment.get_template("Entity.java.j2").render(
						**entity.to_template_context(project.package)
					)
					for entity in project.entities
				}
				self.assertEqual(
					project.entities[0].relations[0].type,
					student_type,
				)
				self.assertEqual(
					project.entities[1].relations[0].type,
					course_type,
				)
				self.assertIn(student_annotation, generated["Student"])
				self.assertIn(course_annotation, generated["Course"])

	def test_supports_unidirectional_one_to_many_template(self):
		project = build_project_model(
			make_model({
				"Parent": entity({"type": "OneToMany", "target": "Child", "field": "children"}),
				"Child": entity(),
			}),
			{},
		)
		context = project.entities[0].to_template_context(project.package)
		environment = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)))
		environment.filters["java_type"] = lambda value: value
		generated = environment.get_template("Entity.java.j2").render(**context)

		self.assertIn("@OneToMany", generated)
		self.assertNotIn("mappedBy = \"None\"", generated)

	def test_rejects_unsupported_multiplicity(self):
		with self.assertRaisesRegex(ValueError, "Unsupported multiplicity"):
			self.parse('Student "0..0" -- "1" Course')


if __name__ == "__main__":
	unittest.main()
