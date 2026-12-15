# B1 – Audyt istniejących testów

## 1. Cel audytu

Celem audytu jest analiza istniejących mechanizmów testowania i walidacji w projekcie generatora kodu.

Audyt ma określić:

* jakie elementy generatora i wygenerowanej aplikacji są obecnie sprawdzane;
* jakie błędy mogą zostać wykryte przez istniejące mechanizmy;
* jakie obszary nie są wystarczająco testowane;
* jakie testy warto dodać w kolejnych etapach projektu.

---

## 2. Zakres audytu

Analizą objęto następujące pliki i mechanizmy:

| Plik / mechanizm | Rola w projekcie |
| :--- | :--- |
| `generator/validate_model.py` | Wstępna walidacja modelu wejściowego YAML. |
| `generator/generate.py` | Główny skrypt odpowiedzialny za generowanie aplikacji na podstawie modelu. |
| `generator/templates/ApplicationTests.java.j2` | Szablon testu jednostkowego generowanego razem z aplikacją. |
| `evaluation/evaluate_generation.py` | Ocena zgodności wygenerowanego kodu z modelem wejściowym. |
| `Jenkinsfile.v4` | Definicja etapów pipeline'u CI/CD i kolejności uruchamiania kontroli. |
| `deployment/tests` | Testy związane z niezawodnością procesu wdrażania. |

Audyt koncentruje się na testach generatora i poprawności wygenerowanego kodu. Testy znajdujące się w `deployment/tests` zostały uwzględnione jako osobna kategoria, ponieważ dotyczą niezawodności wdrażania, a nie bezpośrednio poprawności generowania aplikacji.

Plik `Jenkinsfile.v4` analizowano w celu ustalenia, jakie kontrole są wykonywane automatycznie w pipeline'ie. Sam plik Jenkinsfile nie jest testem, lecz opisuje sposób uruchamiania poszczególnych etapów.

---

## 3. Analiza istniejących mechanizmów testowania

### 3.1. Walidacja modelu wejściowego – `generator/validate_model.py`

Skrypt `validate_model.py` odpowiada za podstawową kontrolę modelu wejściowego przed rozpoczęciem generowania aplikacji.

Obecnie sprawdzane są następujące warunki:

* istnienie projektu;
* istnienie sekcji `entities`;
* obecność pól w każdej encji;
* obecność pola identyfikatora (`id`) w każdej encji.

**Ograniczenia:**

Walidacja ma charakter podstawowy. Nie obejmuje pełnej kontroli poprawności typów danych, definicji relacji między encjami ani wszystkich możliwych błędów w strukturze modelu.

Oznacza to, że niektóre niepoprawne lub niekompletne definicje mogą przejść przez tę walidację i spowodować problemy na późniejszych etapach generowania.

### 3.2. Test wygenerowanej aplikacji – `ApplicationTests.java.j2`

W projekcie znajduje się szablon `ApplicationTests.java.j2`, na podstawie którego generowany jest test aplikacji Spring Boot.

Obecnie test zawiera metodę `contextLoads()`, której zadaniem jest sprawdzenie, czy kontekst aplikacji Spring zostaje poprawnie załadowany.

**Co jest sprawdzane:**

* możliwość uruchomienia kontekstu aplikacji Spring;
* podstawowa poprawność konfiguracji aplikacji na etapie inicjalizacji.

**Ograniczenia:**

Test nie sprawdza działania endpointów REST ani poprawności operacji na danych.

W szczególności nie weryfikuje:

* tworzenia nowych rekordów;
* odczytywania danych;
* aktualizowania istniejących rekordów;
* usuwania rekordów;
* poprawności zapisu i odczytu danych w bazie.

W związku z tym poprawne przejście tego testu nie oznacza jeszcze, że wygenerowana aplikacja realizuje poprawnie wszystkie wymagane operacje.

### 3.3. Ocena wygenerowanego kodu – `evaluation/evaluate_generation.py`

Skrypt `evaluate_generation.py` służy do oceny zgodności wygenerowanej aplikacji z modelem wejściowym.

Sprawdza między innymi:

* obecność klas encji;
* obecność wymaganych pól i zgodność ich typów;
* obecność adnotacji identyfikatora `@Id`;
* wybrane importy i adnotacje walidacyjne, np. `@NotNull`, `@Email` i `@Size`;
* definicje relacji między encjami oraz atrybuty `mappedBy`;
* obecność podstawowych warstw architektury: Repository, Service i Controller;
* obecność adnotacji związanych z kontrolerami REST;
* obecność operacji REST wymaganych przez konfigurację.

Skrypt generuje raport `generation-report.json`, który zawiera wyniki oceny zgodności.

**Ograniczenia:**

Ocena opiera się przede wszystkim na analizie struktury wygenerowanego kodu źródłowego.

Nie potwierdza ona w pełni, że:

* endpointy REST działają poprawnie podczas uruchomienia aplikacji;
* operacje CRUD rzeczywiście wykonują poprawne operacje na bazie danych;
* wygenerowane aplikacje poprawnie obsługują różne przypadki danych wejściowych;
* wszystkie relacje między encjami działają poprawnie w czasie wykonania.

Wynik pozytywny oznacza więc zgodność w zakresie sprawdzanych elementów, ale nie stanowi pełnego potwierdzenia funkcjonalności aplikacji.

### 3.4. Kontrole wykonywane w pipeline – `Jenkinsfile.v4`

Plik `Jenkinsfile.v4` definiuje kolejność etapów wykonywanych w procesie CI/CD.

W analizowanej wersji pipeline'u występują między innymi:

* pobieranie kodu z repozytorium;
* skanowanie sekretów za pomocą Gitleaks;
* konfiguracja aplikacji;
* przygotowanie środowiska Python;
* testy niezawodności wdrażania;
* walidacja modelu wejściowego;
* generowanie aplikacji;
* sprawdzanie obecności oczekiwanych plików wynikowych;
* ocena zgodności wygenerowanego kodu;
* analiza kodu za pomocą Semgrep;
* budowanie i weryfikacja projektu Maven;
* budowanie obrazu Docker;
* skanowanie obrazu za pomocą Trivy;
* wdrażanie i weryfikacja aplikacji.

**Znaczenie dla audytu:**

Jenkinsfile pokazuje, w jaki sposób istniejące kontrole są integrowane w automatycznym procesie CI/CD.

Należy jednak rozróżnić:

* kontrole poprawności modelu i wygenerowanego kodu;
* testy funkcjonalne wygenerowanej aplikacji;
* kontrole bezpieczeństwa;
* testy niezawodności wdrażania.

Nie wszystkie etapy pipeline'u bezpośrednio sprawdzają jakość pracy generatora.

### 3.5. Testy wdrażania – `deployment/tests`

Katalog `deployment/tests` zawiera testy związane z niezawodnością procesu wdrażania.

Testy te stanowią część infrastruktury CI/CD i są istotne dla ogólnej jakości projektu.

Nie należy jednak traktować ich jako bezpośrednich testów poprawności generatora, ponieważ ich głównym celem jest sprawdzanie mechanizmów związanych z wdrażaniem, a nie zgodności wygenerowanego kodu z modelem wejściowym.

Z tego powodu zostały uwzględnione w audycie jako osobna kategoria.

---

## 4. Wyniki analizy

Na podstawie przeanalizowanych plików można wyróżnić następujące mechanizmy kontroli jakości:

| Obszar | Istniejący mechanizm | Zakres kontroli |
| :--- | :--- | :--- |
| Model wejściowy | `validate_model.py` | Podstawowa struktura modelu i obecność wymaganych elementów. |
| Wygenerowana aplikacja | `ApplicationTests.java.j2` | Poprawne załadowanie kontekstu Spring. |
| Zgodność kodu | `evaluate_generation.py` | Wybrane elementy struktury i zgodności kodu z modelem. |
| Proces CI/CD | `Jenkinsfile.v4` | Automatyczne uruchamianie walidacji, generowania, analizy i budowania aplikacji. |
| Wdrażanie | `deployment/tests` | Kontrole związane z niezawodnością wdrażania. |

Analiza wskazuje, że projekt posiada już kilka mechanizmów kontroli jakości, jednak ich zakres jest ograniczony.

Najbardziej rozwiniętym mechanizmem związanym bezpośrednio z oceną wygenerowanego kodu jest `evaluate_generation.py`. Pozostałe mechanizmy sprawdzają głównie podstawową poprawność modelu, możliwość uruchomienia kontekstu aplikacji lub elementy procesu CI/CD.

---

## 5. Zidentyfikowane luki w testowaniu

Na podstawie przeanalizowanych plików zidentyfikowano następujące obszary wymagające dalszej weryfikacji lub rozszerzenia:

1. **Ograniczona walidacja modelu wejściowego**
   Obecna walidacja nie obejmuje wszystkich możliwych błędów dotyczących typów danych, relacji i struktury modelu.

2. **Brak testów funkcjonalnych operacji CRUD w analizowanym szablonie**
   Test `contextLoads()` nie sprawdza tworzenia, odczytu, aktualizacji ani usuwania danych.

3. **Ograniczona weryfikacja działania wygenerowanych endpointów REST**
   Analiza struktury kodu nie potwierdza, że endpointy działają poprawnie podczas wykonywania aplikacji.

4. **Ograniczona weryfikacja relacji między encjami**
   Sprawdzanie obecności wybranych adnotacji nie gwarantuje poprawnego działania relacji w czasie wykonania.

5. **Brak pełnej weryfikacji zachowania generatora dla różnych modeli wejściowych w ramach przeprowadzonego audytu**
   Konieczne są dalsze eksperymenty z modelami o różnej strukturze i złożoności, aby ocenić uniwersalność generatora.

6. **Brak pełnego potwierdzenia jakości wygenerowanej aplikacji na podstawie samych kontroli statycznych**
   Potrzebne są dodatkowe testy uruchomieniowe i funkcjonalne.

Powyższe luki wskazują kierunki dalszych prac, ale nie oznaczają, że wszystkie wymienione problemy występują w każdym wygenerowanym projekcie.

---

## 6. Wnioski

Przeprowadzony audyt wskazuje, że w projekcie istnieją podstawowe mechanizmy walidacji modelu, oceny wygenerowanego kodu oraz kontroli procesu CI/CD.

Obecne rozwiązania pozwalają wykryć część błędów strukturalnych i konfiguracyjnych, jednak nie zapewniają pełnej weryfikacji funkcjonalności wygenerowanej aplikacji.

Najważniejsze obszary wymagające rozszerzenia to:

* dokładniejsza walidacja modeli wejściowych;
* testowanie operacji CRUD;
* testowanie endpointów REST;
* weryfikacja działania relacji między encjami;
* eksperymenty z różnymi modelami wejściowymi w celu oceny uniwersalności generatora.

Wyniki audytu mogą stanowić podstawę do zaplanowania kolejnych testów i eksperymentów w projekcie.

---

W związku z tym przedstawione wyniki opisują mechanizmy widoczne w przeanalizowanych plikach. Przed ostatecznym potwierdzeniem skuteczności testów konieczne jest ich uruchomienie oraz przeprowadzenie dodatkowych eksperymentów.
