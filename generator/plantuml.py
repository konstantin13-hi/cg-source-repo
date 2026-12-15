import re
from pathlib import Path


CLASS_PATTERN = re.compile(r"^\s*class\s+(\w+)\s*\{")
RELATION_PATTERN = re.compile(
	r"^\s*(\w+)\s+\"([^\"]+)\"\s+"
	r"(?:[<|o*]+)?[-.]+(?:[<>|o*]+)?\s+"
	r"\"([^\"]+)\"\s+(\w+)(?:\s*:\s*(\w+))?"
)
CARDINALITY_PATTERN = re.compile(
	r"^(?:1|0\.\.1|1\.\.1|\*|0\.\.\*|1\.\.\*)$"
)


def _parse_field(line: str) -> tuple[str, str] | None:
	line = line.strip()

	if not line or line.startswith(("@", "}", "..", "--")):
		return None

	line = re.sub(r"^[+\-#~]\s*", "", line)
	line = re.sub(r"\s*<<[^>]+>>", "", line).strip()

	if ":" in line:
		name, field_type = [part.strip() for part in line.split(":", 1)]
	else:
		parts = line.split()
		if len(parts) != 2:
			return None
		field_type, name = parts

	if not re.match(r"^[A-Za-z_$][A-Za-z0-9_$]*$", name):
		return None

	return name, field_type


def _is_many(cardinality: str, line: str) -> bool:
	if not CARDINALITY_PATTERN.fullmatch(cardinality):
		raise ValueError(
			f"Unsupported multiplicity '{cardinality}' in PlantUML relationship: {line}"
		)
	return cardinality in {"*", "0..*", "1..*"}


def _lower_first(value: str) -> str:
	return value[:1].lower() + value[1:]


def parse_plantuml(path: Path, package: str) -> dict:
	lines = path.read_text(encoding="utf-8").splitlines()
	entities: dict[str, dict] = {}
	relations: list[dict] = []
	current_entity: str | None = None

	for line in lines:
		class_match = CLASS_PATTERN.match(line)

		if class_match:
			current_entity = class_match.group(1)
			entities.setdefault(current_entity, {"fields": {}})
			continue

		if current_entity and line.strip() == "}":
			current_entity = None
			continue

		if current_entity:
			field = _parse_field(line)
			if field:
				field_name, field_type = field
				entities[current_entity]["fields"][field_name] = {
					"type": field_type,
				}
			continue

		relation_match = RELATION_PATTERN.match(line)
		if relation_match:
			source, source_cardinality, target_cardinality, target, field = (
				relation_match.groups()
			)
			source_many = _is_many(source_cardinality, line)
			target_many = _is_many(target_cardinality, line)

			if source not in entities:
				entities[source] = {"fields": {}}
			if target not in entities:
				entities[target] = {"fields": {}}

			source_type = (
				"ManyToMany" if source_many and target_many else
				"OneToMany" if target_many else
				"ManyToOne" if source_many else
				"OneToOne"
			)
			target_type = (
				"ManyToMany" if source_many and target_many else
				"OneToMany" if source_many else
				"ManyToOne" if target_many else
				"OneToOne"
			)
			source_field = field or _lower_first(target)
			if target == source and field is None:
				target_field = _lower_first(source) + "Related"
			else:
				target_field = _lower_first(source)

			source_relation = {
				"type": source_type,
				"target": target,
				"field": source_field,
			}
			target_relation = {
				"type": target_type,
				"target": source,
				"field": target_field,
			}
			if source_type == "OneToMany":
				source_relation["mappedBy"] = target_field
			if target_type != "ManyToOne":
				target_relation["mappedBy"] = source_field

			relations.append({"entity": source, "relation": source_relation})
			relations.append({"entity": target, "relation": target_relation})

	if not entities:
		raise ValueError(f"PlantUML file contains no classes: {path}")

	for entity_name, entity in entities.items():
		if "id" not in entity["fields"]:
			entity["fields"] = {
				"id": {"type": "Long"},
				**entity["fields"],
			}

	for relation in relations:
		entities[relation["entity"]].setdefault("relations", []).append(
			relation["relation"]
		)

	return {
		"project": {
			"name": path.stem,
			"package": package,
		},
		"entities": entities,
	}
