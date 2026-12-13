import re
from pathlib import Path


CLASS_PATTERN = re.compile(r"^\s*class\s+(\w+)\s*\{")
RELATION_PATTERN = re.compile(
	r"^\s*(\w+)\s+\"([^\"]+)\"\s+[-.]+[<>|*]*\s+"
	r"\"([^\"]+)\"\s+(\w+)(?:\s*:\s*(\w+))?"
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

			if source not in entities:
				entities[source] = {"fields": {}}
			if target not in entities:
				entities[target] = {"fields": {}}

			if source_cardinality == "*" and target_cardinality == "*":
				relation_type = "ManyToMany"
			elif source_cardinality == "*":
				relation_type = "ManyToOne"
			elif target_cardinality == "*":
				relation_type = "OneToMany"
			else:
				relation_type = "OneToOne"

			relations.append({
				"source": source,
				"type": relation_type,
				"target": target,
				"field": field or target[:1].lower() + target[1:],
			})

	if not entities:
		raise ValueError(f"Plik PlantUML nie zawiera żadnych klas: {path}")

	for entity_name, entity in entities.items():
		if "id" not in entity["fields"]:
			entity["fields"] = {
				"id": {"type": "Long"},
				**entity["fields"],
			}

	for relation in relations:
		source = relation.pop("source")
		entities[source].setdefault("relations", []).append(relation)

	return {
		"project": {
			"name": path.stem,
			"package": package,
		},
		"entities": entities,
	}
