from dataclasses import dataclass
import re


DEFAULT_OPERATIONS = frozenset({"read", "create", "delete"})

ALLOWED_OPERATIONS = frozenset({
	"read",
	"create",
	"update",
	"delete",
})

JAVA_TYPES = {
	"Long": "Long",
	"String": "String",
	"Integer": "Integer",
	"Boolean": "Boolean",
	"Date": "LocalDate",
}

JAVA_IDENTIFIER = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*$")


@dataclass(frozen=True)
class FieldModel:
	name: str
	type: str
	required: bool = False
	min_length: int | None = None
	max_length: int | None = None
	pattern: str | None = None
	is_id: bool = False

	def to_template_dict(self) -> dict:
		return {
			"type": self.type,
			"required": self.required,
			"min": self.min_length,
			"max": self.max_length,
			"pattern": self.pattern,
		}


@dataclass(frozen=True)
class RelationModel:
	type: str
	target: str
	field: str
	mapped_by: str | None = None

	def to_template_dict(self) -> dict:
		return {
			"type": self.type,
			"target": self.target,
			"field": self.field,
			"mappedBy": self.mapped_by,
		}


@dataclass(frozen=True)
class EntityModel:
	name: str
	fields: tuple[FieldModel, ...]
	relations: tuple[RelationModel, ...]
	operations: frozenset[str]
	id_field: FieldModel

	def to_template_context(self, package: str) -> dict:
		return {
			"package": package,
			"entity_name": self.name,
			"fields": {
				field.name: field.to_template_dict()
				for field in self.fields
			},
			"relations": [
				relation.to_template_dict()
				for relation in self.relations
			],
			"operations": self.operations,
			"id_field": {
				"name": self.id_field.name,
				"type": self.id_field.type,
			},
		}


@dataclass(frozen=True)
class ProjectModel:
	name: str
	package: str
	entities: tuple[EntityModel, ...]


def _validate_identifier(value: str, description: str) -> None:
	if not isinstance(value, str) or not JAVA_IDENTIFIER.match(value):
		raise ValueError(
			f"{description} '{value}' nie jest poprawnym identyfikatorem Java"
		)


def _validate_package(package: str) -> None:
	parts = package.split(".")

	if not parts or any(not JAVA_IDENTIFIER.match(part) for part in parts):
		raise ValueError(f"Niepoprawna nazwa pakietu Java: '{package}'")


def _build_fields(entity_name: str, raw_fields: dict) -> tuple[FieldModel, ...]:
	if not isinstance(raw_fields, dict) or not raw_fields:
		raise ValueError(f"Encja '{entity_name}' musi mieć pola")

	fields = []

	for field_name, raw_field in raw_fields.items():
		_validate_identifier(
			field_name,
			f"Nazwa pola w encji '{entity_name}'",
		)

		if not isinstance(raw_field, dict):
			raise ValueError(
				f"Definicja pola '{entity_name}.{field_name}' musi być obiektem"
			)

		field_type = raw_field.get("type")

		if field_type not in JAVA_TYPES:
			raise ValueError(
				f"Nieznany typ '{field_type}' w polu "
				f"'{entity_name}.{field_name}'. "
				f"Dozwolone typy: {', '.join(JAVA_TYPES)}"
			)

		fields.append(
			FieldModel(
				name=field_name,
				type=field_type,
				required=bool(raw_field.get("required")),
				min_length=raw_field.get("min"),
				max_length=raw_field.get("max"),
				pattern=raw_field.get("pattern"),
				is_id=field_name == "id",
			)
		)

	id_fields = [field for field in fields if field.is_id]

	if len(id_fields) != 1:
		raise ValueError(
			f"Encja '{entity_name}' musi mieć dokładnie jedno pole 'id'"
		)

	return tuple(fields)


def _build_relations(
	entity_name: str,
	raw_relations: list | None,
) -> tuple[RelationModel, ...]:
	relations = []

	for raw_relation in raw_relations or []:
		if not isinstance(raw_relation, dict):
			raise ValueError(
				f"Relacja w encji '{entity_name}' musi być obiektem"
			)

		relation_type = raw_relation.get("type")
		target = raw_relation.get("target")
		field = raw_relation.get("field")

		if not relation_type or not target or not field:
			raise ValueError(
				f"Relacja w encji '{entity_name}' musi mieć "
				"type, target i field"
			)

		_validate_identifier(
			field,
			f"Nazwa pola relacji w encji '{entity_name}'",
		)

		relations.append(
			RelationModel(
				type=relation_type,
				target=target,
				field=field,
				mapped_by=raw_relation.get("mappedBy"),
			)
		)

	return tuple(relations)


def build_project_model(
	raw_model: dict,
	operations_by_entity: dict[str, set[str]],
) -> ProjectModel:
	if not isinstance(raw_model, dict):
		raise ValueError("Model YAML musi być obiektem")

	project = raw_model.get("project")
	raw_entities = raw_model.get("entities")

	if not isinstance(project, dict):
		raise ValueError("Brak sekcji 'project'")

	if not isinstance(raw_entities, dict) or not raw_entities:
		raise ValueError("Brak sekcji 'entities'")

	project_name = project.get("name", "GeneratedApplication")
	package = project.get("package")

	if not package:
		raise ValueError("Brak pola 'project.package'")

	_validate_package(package)

	entity_names = set(raw_entities)
	entities = []

	for entity_name, raw_entity in raw_entities.items():
		_validate_identifier(entity_name, "Nazwa encji")

		if not isinstance(raw_entity, dict):
			raise ValueError(
				f"Definicja encji '{entity_name}' musi być obiektem"
			)

		fields = _build_fields(entity_name, raw_entity.get("fields"))
		relations = _build_relations(
			entity_name,
			raw_entity.get("relations", []),
		)

		for relation in relations:
			if relation.target not in entity_names:
				raise ValueError(
					f"Encja '{entity_name}' odwołuje się do "
					f"nieistniejącej encji '{relation.target}'"
				)

		operations = frozenset(
			operations_by_entity.get(entity_name, DEFAULT_OPERATIONS)
		)
		invalid_operations = operations - ALLOWED_OPERATIONS

		if invalid_operations:
			raise ValueError(
				f"Nieznane operacje dla encji '{entity_name}': "
				f"{', '.join(sorted(invalid_operations))}"
			)

		id_field = next(field for field in fields if field.is_id)

		entities.append(
			EntityModel(
				name=entity_name,
				fields=fields,
				relations=relations,
				operations=operations,
				id_field=id_field,
			)
		)

	unknown_entities = set(operations_by_entity) - entity_names

	if unknown_entities:
		raise ValueError(
			"usecases.yaml zawiera nieznane encje: "
			+ ", ".join(sorted(unknown_entities))
		)

	return ProjectModel(
		name=project_name,
		package=package,
		entities=tuple(entities),
	)
