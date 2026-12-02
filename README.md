# CG/CI/CD Source Repository

This repository contains project artifacts and the code generator.

## Idea

Design artifacts are the source of truth. After every change in `artifacts/model.yaml`,
Jenkins validates the artifacts, generates application code and pushes it to the generated application repository.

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

## Standard healthchecku

Każda generowana aplikacja Spring Boot udostępnia endpoint `GET /actuator/health`.
Jenkins uruchamia kontener, odpytuje ten endpoint do 30 razy co 2 sekundy i uznaje
wdrożenie za udane wyłącznie po otrzymaniu odpowiedzi HTTP 2xx. Promocja obrazu
do `generated-app:stable` następuje dopiero po pozytywnym healthchecku; po
przekroczeniu limitu prób pipeline kończy się statusem FAILURE i wypisuje logi
kontenera.

Adres endpointu oraz parametry oczekiwania są zebrane w zmiennych środowiskowych
Jenkins: `HEALTHCHECK_URL`, `HEALTHCHECK_ATTEMPTS` i
`HEALTHCHECK_INTERVAL_SECONDS`.

## Polityka retencji środowiska

Pipeline oznacza obrazy etykietą `com.example.project=generated-app` i nadaje im
tag odpowiadający numerowi buildu, np. `generated-app:42`. Po pomyślnym health
checku obraz jest promowany do `generated-app:stable`.

Zachowywane są trzy najnowsze obrazy wersjonowane. Starsze obrazy, dangling
images oraz zatrzymane kontenery oznaczone etykietą projektu są automatycznie
usuwane. Katalog wygenerowanego repozytorium i lokalne środowisko `.venv` są
usuwane po każdym uruchomieniu pipeline’u, również po błędzie.

Do działania cleanupu agent Jenkins musi mieć dostęp do Docker Daemon. Retencja
jest lokalna dla agenta, dlatego przy wielu agentach należy kierować job na ten
sam host albo zastosować wspólny registry i jego politykę retencji.

Rollback do jednej z zachowanych wersji można wykonać, uruchamiając kontener z
konkretnym tagiem, np. `generated-app:41`, zamiast z tagiem `stable`.
