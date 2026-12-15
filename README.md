# CG/CI/CD Source Repository

This repository contains project artifacts and the code generator.

## Idea

Design artifacts are the source of truth. After every change in `artifacts/model.yaml`
or a PlantUML input file, the generator creates application code for the generated
application repository.

YAML relationships support `ManyToOne`, `OneToOne`, `OneToMany` and `ManyToMany`.
An optional `mappedBy` must name an owning relationship field on the target entity
and use a compatible relationship type. PlantUML associations accept `1`, `0..1`,
`1..1`, `*`, `0..*` and `1..*` multiplicities and generate both association ends.

## Local generation

```bash
pip install -r requirements.txt
python generator/validate_model.py artifacts/model.yaml
python generator/generate.py artifacts/model.yaml ../generated-app-repo
```

## CG/CI/CD flow

```text
Project artifacts -> Code generator -> Generated app repo -> Build/Test/Docker/Deploy
```
