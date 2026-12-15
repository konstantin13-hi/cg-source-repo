# B2 – Infrastruktura testowa JUnit i Maven

## 1. Cel zadania

Celem zadania B2 było skonfigurowanie infrastruktury testowej w projekcie generowania kodu w procesie CI/CD.
Konfiguracja miała umożliwiać uruchamianie testów jednostkowych i integracyjnych za pomocą Maven oraz publikowanie raportów z testów w Jenkinsie.


W tym celu wykorzystano dwa pluginy Maven:

* **Maven Surefire Plugin** – do uruchamiania testów jednostkowych;
* **Maven Failsafe Plugin** – do uruchamiania testów integracyjnych.

---

## 2. Wprowadzone zmiany

### 2.1. Plik: `generator/templates/pom.xml.j2`

W szablonie pliku Maven POM dodano konfigurację dwóch pluginów odpowiedzialnych za wykonywanie testów.

**Maven Surefire Plugin – wersja 3.5.4**

Plugin odpowiada za uruchamianie testów jednostkowych podczas fazy `test` cyklu Maven.

Dodana konfiguracja:

* wersja pluginu: `3.5.4`;
* parametr `useModulePath` ustawiony na `false`.

**Maven Failsafe Plugin – wersja 3.5.4**

Plugin odpowiada za uruchamianie testów integracyjnych. Jego konfigurację przygotowano tak, aby testy były wykonywane podczas faz `integration-test` i `verify`.

Najważniejsze ustawienia:

* wersja pluginu: `3.5.4`;
* cele (`goals`): `integration-test` oraz `verify`;
* wzorzec wyszukiwania testów: `**/*IT.java`;
* parametr `useModulePath` ustawiony na `false`.

Dzięki temu klasy testowe, których nazwy kończą się sufiksem `IT`, mogą być wykrywane i uruchamiane przez Failsafe.


### 2.2. Plik: `Jenkinsfile.v4`

W sekcji `post { always { ... } }` dodano publikowanie raportów testów integracyjnych za pomocą kroku `junit`.

Dodana konfiguracja:

```groovy
junit(
    testResults: 'generated-output/target/failsafe-reports/*.xml',
    allowEmptyResults: true
)
```

Konfigurację umieszczono obok istniejącego kroku publikującego raporty Surefire:

```groovy
junit(
    testResults: 'generated-output/target/surefire-reports/*.xml',
    allowEmptyResults: true
)
```

Parametr `allowEmptyResults: true` pozwala Jenkinsowi kontynuować obsługę raportów również wtedy, gdy nie znaleziono plików XML, na przykład gdy w danym przebiegu nie wygenerowano raportów testów integracyjnych.


Dzięki temu Jenkins może zbierać i prezentować wyniki obu rodzajów testów w ramach pipeline'u CI/CD, co ułatwia analizę poprawności generowanej aplikacji.

---

## 3. Przygotowanie środowiska testowego

Testy przeprowadzono na maszynie wirtualnej.

Wykorzystane narzędzia i wersje:

| Narzędzie | Wersja / konfiguracja |
| :--- | :--- |
| Java OpenJDK | `21.0.13.1` |
| Apache Maven | `3.8.7` |
| Python | Python 3, środowisko `.venv` |
| JUnit | JUnit 5 (`spring-boot-starter-test`) |
| Maven Surefire Plugin | `3.5.4` |
| Maven Failsafe Plugin | `3.5.4` |

W repozytorium źródłowym zainstalowano zależności Pythona z pliku `requirements.txt`:

```bash
pip install -r requirements.txt
```

Zainstalowane biblioteki:

* PyYAML `6.0.2`;
* Jinja2 `3.1.6`.

Następnie sprawdzono poprawność modelu wejściowego:

```bash
python generator/validate_model.py artifacts/model.yaml
```

Wynik:

```text
Model validation passed.
```

Po poprawnej walidacji wygenerowano aplikację:

```bash
python generator/generate.py artifacts/model.yaml ../generated-app-repo
```

Aplikacja została wygenerowana w katalogu `generated-app-repo`, poza repozytorium źródłowym.

---

## 4. Przeprowadzone testy

### 4.1. Pierwsze uruchomienie Maven

W katalogu wygenerowanej aplikacji wykonano polecenie:

```bash
mvn -B clean verify
```

Podczas pierwszego uruchomienia:

* Maven poprawnie wykonał cykl budowania projektu;
* Surefire uruchomił test jednostkowy `ApplicationTests`;
* Failsafe został uruchomiony w fazach `integration-test` i `verify`;
* nie znaleziono jeszcze testów integracyjnych (`No tests to run`).

Wynik budowania:

```text
BUILD SUCCESS
```

Wygenerowany raport Surefire:

```text
target/surefire-reports/TEST-com.example.university.ApplicationTests.xml
```

### 4.2. Weryfikacja działania Failsafe

Aby sprawdzić, czy Failsafe poprawnie wykrywa testy integracyjne, utworzono tymczasową klasę `ApplicationIT.java` w katalogu wygenerowanej aplikacji:

```text
src/test/java/com/example/university/ApplicationIT.java
```

Klasa zawierała test uruchomienia kontekstu aplikacji Spring Boot:

```java
package com.example.university;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class ApplicationIT {

    @Test
    void applicationContextStarts() {
    }
}
```

Następnie ponownie wykonano polecenie:

```bash
mvn -B clean verify
```

Failsafe poprawnie wykrył i uruchomił test `ApplicationIT`.

Wynik:

```text
Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
-- in com.example.university.ApplicationIT
```

Końcowy rezultat:

```text
BUILD SUCCESS
Total time: 24.107 s
```

W trakcie uruchomienia pojawiły się ostrzeżenia JVM dotyczące dynamicznego ładowania agenta Java (Byte Buddy). Nie spowodowały one niepowodzenia testów ani budowania projektu.

### 4.3. Weryfikacja wygenerowanych raportów

Po zakończeniu testów sprawdzono pliki XML za pomocą polecenia:

```bash
find target -maxdepth 2 -type f -name "*.xml"
```

Otrzymane pliki:

```text
target/surefire-reports/TEST-com.example.university.ApplicationTests.xml
target/failsafe-reports/failsafe-summary.xml
target/failsafe-reports/TEST-com.example.university.ApplicationIT.xml
```

Obecność raportów potwierdziła, że:

* Surefire wygenerował raport testu jednostkowego;
* Failsafe wygenerował raport testu integracyjnego;
* Failsafe zapisał również podsumowanie wykonania testów.

---


## 5. Rezultaty

W ramach zadania B2 wykonano następujące prace:

1. Skonfigurowano Maven Surefire do uruchamiania testów jednostkowych.
2. Skonfigurowano Maven Failsafe do uruchamiania testów integracyjnych.
3. Określono konwencję nazewnictwa testów integracyjnych `*IT.java`.
4. Dodano w Jenkinsfile publikowanie raportów Surefire i Failsafe.
5. Zweryfikowano poprawność modelu wejściowego i wygenerowano aplikację.
6. Przeprowadzono lokalną weryfikację konfiguracji za pomocą `mvn -B clean verify`.
7. Potwierdzono poprawne wykonanie testu jednostkowego oraz testu integracyjnego.
8. Potwierdzono wygenerowanie raportów XML obu typów.

**Wniosek**

Zadanie B2 zostało zrealizowane. Infrastruktura Maven została rozszerzona o obsługę testów jednostkowych i integracyjnych, a Jenkinsfile przygotowano do publikowania raportów obu rodzajów testów.

Lokalne testy zakończyły się wynikiem `BUILD SUCCESS`. Konfiguracja publikowania raportów w Jenkinsie została wprowadzona w pliku `Jenkinsfile.v4`, ale jej działanie nie było jeszcze weryfikowane poprzez osobne uruchomienie pipeline'u w Jenkinsie.

**Uwaga:** Klasa `ApplicationIT.java` została utworzona tymczasowo wyłącznie w wygenerowanej aplikacji na potrzeby sprawdzenia działania Failsafe. Nie została dodana do szablonu generatora ani do repozytorium źródłowego jako stały test projektu.

