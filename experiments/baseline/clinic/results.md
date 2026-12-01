# Baseline Experiment — Clinic

## Objective

Evaluate the ability of the existing code generator to generate a Spring Boot application from a different domain model without modifying the generator or its templates.

## Input Model

| Metric | Value |
|---|---:|
| Entities | 3 |
| Attributes, including IDs | 9 |
| Relationships | 2 |
| Use cases | 8 |
| Required attributes | 4 |
| Distinct data types | 4 |

## Experimental Environment

- Generator baseline: baseline-v1 (b4e5dc4)
- Operating system: macOS
- Architecture: ARM64
- Python: 3.13
- PyYAML: 6.0.2
- Jinja2: 3.1.4
- Maven: 3.9.15
- Maven Java runtime: GraalVM JDK 21.0.4
- Java compilation target: 17

## Results

| Metric | Result |
|---|---|
| Model validation | PASS |
| Code generation | PASS |
| Generation duration | 0.208 s |
| Generated files | 19 |
| Generated Java files | 14 |
| Main Java source files | 13 |
| Generated test files | 1 |
| Compilation | FAIL |
| Compilation errors | 3 |
| Maven wall-clock duration | 1.997 s |
| Maven reported duration | 1.187 s |
| Automated tests | NOT EXECUTED |
| Docker build | NOT EXECUTED |
| Deployment | NOT EXECUTED |

## Identified Defect

**ID:** GEN-001

**Title:** Missing Java import for LocalDate

**Component:** generator/templates/Entity.java.j2

**Input:** Field with type Date

**Expected behaviour:** Generate a valid Java field of type LocalDate with the required import.

**Actual behaviour:** LocalDate is generated without importing java.time.LocalDate.

**Impact:** Compilation failure prevents further integration and deployment.

**Status:** Open

## Additional Observations

- The generator produces the expected application structure.
- Both ManyToOne relationships are represented in the generated entity.
- The Date field is correctly mapped to LocalDate.
- The Double field is correctly represented in the generated source code.
- Required field annotations are generated for the inspected Appointment entity.
- Successful model validation does not guarantee compilable Java code.

## Conclusion

The baseline generator supports structural code generation for the Clinic domain but fails to produce a compilable application due to incomplete Java type import handling.

The identified defect provides an empirically justified requirement for further generator development.

## Limitations

This experiment was performed locally in a clean temporary output directory.

The complete Jenkins CG/CI/CD pipeline was not executed. Runtime behaviour, API conformance, security and deployment were not evaluated.

Execution times represent a single local measurement and should not be treated as server-side performance benchmarks.

