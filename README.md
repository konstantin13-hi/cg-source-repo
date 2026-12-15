# CG/CI/CD Source Repository

This repository contains project artifacts and the code generator.

## Idea

Design artifacts are the source of truth. After every change in `artifacts/model.yaml`
or a PlantUML input file, the generator creates application code for the generated
application repository.

## Formal model specification

Model and use-case artifacts are validated against formal JSON Schemas before generation:

- `generator/schemas/model.schema.json`
- `generator/schemas/usecases.schema.json`

Supported model constructs:

- `project.name` and `project.package` describe the application.
- Entities are Java-compatible identifiers and require exactly one field named `id`.
- Fields support `Long`, `String`, `Integer`, `Double`, `Boolean` and `Date`.
- Field options are `required`, `min`, `max` and `pattern`.
- Relationships support `ManyToOne`, `OneToOne`, `OneToMany` and `ManyToMany`.
- Every relationship has `target` and `field`. `mappedBy` is supported on `OneToMany`, `OneToOne` and `ManyToMany` and must point to a compatible owning field on the target entity.
- Use cases contain `entity` and `operation`; operations are `read`, `create`, `update` and `delete`.

Validation is independent of Python assertions. Validation errors include a JSON-style path, for example `$.entities.Student.fields.name`.

PlantUML associations accept `1`, `0..1`, `1..1`, `*`, `0..*` and `1..*` multiplicities and generate both association ends.

## Local generation

```bash
pip install -r requirements.txt
python generator/validate_model.py artifacts/model.yaml
python generator/generate.py artifacts/model.yaml ../generated-app-repo
python -m unittest discover -s generator/tests -p "test_*.py"
```

## CG/CI/CD flow

```text
Project artifacts -> Code generator -> Generated app repo -> Build/Test/Docker/Deploy
```
