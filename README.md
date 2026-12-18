# MyDesk

System rezerwacji biurek i sal konferencyjnych.

## Technologie

- Backend: Python, FastAPI, SQLAlchemy
- Frontend: React, TypeScript, Vite
- Baza danych: PostgreSQL

## Wymagania

- Python 3.10+
- Node.js 22.12+ i npm
- PostgreSQL 16+ (z dostępnym rozszerzeniem `btree_gist`)
- Git Bash, Linux lub macOS (skrypty używają `sh`)
- `curl` (potrzebny przez `start-all.sh` do sprawdzenia gotowości backendu)

## Szybki start

Uruchom cały projekt jedną komendą:

```sh
sh ./start-all.sh
```

Skrypt automatycznie:

1. tworzy środowisko `.venv`,
2. kopiuje `.env.example` do `.env`, jeśli `.env` nie istnieje,
3. instaluje zależności backendu i frontendu,
4. uruchamia backend,
5. czeka na jego gotowość,
6. uruchamia frontend.

## Ręczna instalacja i konfiguracja

W katalogu projektu wykonaj:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cd frontend
npm ci
cd ..
```

Na Windowsie w Git Bash możesz użyć `python` zamiast `python3`.

Utwórz konfigurację:

```sh
cp .env.example .env
```

Następnie sprawdź wartości w `.env`, szczególnie:

```env
DATABASE_URL=postgresql+psycopg2://mydesk_user:change_me@localhost:5432/mydesk_db
TEST_DATABASE_URL=postgresql+psycopg2://mydesk_user:change_me@localhost:5432/mydesk_test
SECRET_KEY=your-secret-key-at-least-32-characters
SEED_ADMIN_EMAIL=admin@mydesk.pl
SEED_ADMIN_PASSWORD=Admin123!
SEED_EMPLOYEE_EMAIL=jan.kowalski@mydesk.pl
SEED_EMPLOYEE_PASSWORD=Pracownik123!
```

Nie nadpisuj istniejącego `.env` bez potrzeby — zawiera lokalną konfigurację.

## Uruchamianie osobnych części

```sh
sh ./start-app.sh       # tylko backend
sh ./start-frontend.sh  # tylko frontend
```

Możesz też użyć tych skryptów po ręcznej instalacji.

## Adresy

- Frontend: <http://127.0.0.1:5173>
- API: <http://127.0.0.1:8000>
- Swagger: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>

## Endpointy API

| Metoda | Endpoint | Dostęp | Opis |
|---|---|---|---|
| POST | `/api/auth/login` | publiczny | Logowanie i token JWT |
| GET | `/api/users/me` | użytkownik | Własne dane |
| PATCH | `/api/users/me/password` | użytkownik | Zmiana własnego hasła |
| GET | `/api/users?search=...` | administrator | Wyszukiwanie po ID, emailu, imieniu lub nazwisku |
| POST | `/api/auth/register` | administrator | Dodanie pracownika |
| PATCH | `/api/users/{id}/activate` | administrator | Aktywacja użytkownika |
| PATCH | `/api/users/{id}/deactivate` | administrator | Dezaktywacja użytkownika |
| GET | `/api/resources` | publiczny | Lista zasobów |
| GET | `/api/resources/availability` | publiczny | Dostępne zasoby w czasie |
| POST | `/api/resources` | administrator | Dodanie zasobu |
| GET | `/api/reservations` | użytkownik | Własne rezerwacje |
| POST | `/api/reservations` | użytkownik | Rezerwacja jednorazowa |
| POST | `/api/reservations/recurring` | użytkownik | Rezerwacja cykliczna |
| PUT | `/api/reservations/{id}` | właściciel/admin | Edycja rezerwacji |
| DELETE | `/api/reservations/{id}` | właściciel/admin | Anulowanie rezerwacji |

## Przykładowe żądania

### Logowanie

```sh
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=jan.kowalski@mydesk.pl&password=Pracownik123!"
```

Skopiuj `access_token` z odpowiedzi i używaj go jako:

```text
Authorization: Bearer <token>
```

### Własne dane

```sh
curl http://127.0.0.1:8000/api/users/me \
  -H "Authorization: Bearer <token>"
```

### Lista zasobów

```sh
curl http://127.0.0.1:8000/api/resources
```

### Rezerwacja

```sh
curl -X POST http://127.0.0.1:8000/api/reservations \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"resource_id":1,"start_time":"2026-11-12T09:00:00","end_time":"2026-11-12T17:00:00"}'
```

### Rezerwacja cykliczna

`weekdays`: `0` oznacza poniedziałek, `6` niedzielę.

```sh
curl -X POST http://127.0.0.1:8000/api/reservations/recurring \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"resource_id":1,"start_time":"2026-11-12T09:00:00","end_time":"2026-11-12T17:00:00","weekdays":[0,2],"repeat_until":"2026-12-01"}'
```

## Testy

Do testów backendu wykorzystywany jest moduł `unittest` z biblioteki standardowej
Python. Frontend jest testowany narzędziem Playwright.

Testy backendu obejmują:

- 26 testów jednostkowych z [test_unit_schema.py](tests/test_unit_schema.py),
  i [test_unit_security.py](tests/test_unit_security.py),
- 18 testów integracyjnych z [test_integration_database.py](tests/test_integration_database.py)
  i [test_integration_reservations_api.py](tests/test_integration_reservations_api.py),
- 11 scenariuszy bezpieczeństwa z [test_security_authentication.py](tests/test_security_authentication.py),
  [test_security_authorization.py](tests/test_security_authorization.py) i
  [test_security_data.py](tests/test_security_data.py),
- 1 test endpointu `/health` z [test_unit_health_endpoint.py](tests/test_unit_health_endpoint.py),
  który zwraca kod `200` i `{"status":"ok"}`.

Testy frontendowe w [app.spec.ts](frontend/tests/app.spec.ts) sprawdzają kluczowe
scenariusze interfejsu, między innymi logowanie, dostępność zasobów, rezerwacje,
edycję i anulowanie rezerwacji oraz responsywność.

Najprościej uruchomić wszystkie testy backendowe i frontendowe:

```sh
sh ./tests/test-all.sh
```

Wszystkie testy backendowe:

```sh
sh ./tests/test-app.sh
```

Wszystkie testy frontendowe:

```sh
sh ./tests/test-frontend.sh
```

Testy integracyjne frontend + działający backend:

```sh
cd frontend
npm run test:integration
```

### Ręczne uruchamianie

Backend:

```sh
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -t . -v
```

Frontend:

```sh
cd frontend
npm ci
npm test
```

### Ciągła integracja (CI)

GitHub Actions uruchamia workflow [`CI`](.github/workflows/ci.yml) po zdarzeniach `push`
i `pull_request`. Workflow uruchamia równolegle dwa zadania na Ubuntu z Pythonem 3.12
i Node.js 22.12.0 (`npm 10.9.0`):

- **`Run tests`** — uruchamia usługę `postgres:16-alpine` dla testów backendu,
  instaluje zależności frontendu przez `npm ci` oraz Chromium z bibliotekami
  systemowymi przez `npx playwright install --with-deps chromium`, a następnie
  uruchamia `sh ./tests/test-all.sh` (testy backendu na PostgreSQL i testy
  Playwright z podstawionymi odpowiedziami API).
- **`Security checks`** — instaluje narzędzia bezpieczeństwa z
  [`requirements-security.txt`](requirements-security.txt) i uruchamia skany SAST oraz SCA
  dla backendu i frontendu (szczegóły poniżej).

[Konfiguracja workflow](https://github.com/MichalKaminski23/MyDesk/blob/main/.github/workflows/ci.yml)

W zakładce Actions wybierz
`CI`, otwórz przebieg dla swojego commita lub pull requesta i kliknij
`Run tests` lub `Security checks`, aby zobaczyć logi. Błąd testu lub wykrycie
podatności kończy zadanie niepowodzeniem. Jeśli testy backendu się nie powiodą,
skrypt kończy działanie przed etapem frontendu.
[Przebiegi w GitHub Actions](https://github.com/MichalKaminski23/MyDesk/actions)

## Kontrola bezpieczeństwa

Projekt wykorzystuje automatyczną statyczną analizę kodu (SAST / lintery bezpieczeństwa)
oraz analizę zależności (SCA) zarówno dla backendu, jak i frontendu. Wersje narzędzi
Pythonowych są przypięte w pliku [`requirements-security.txt`](requirements-security.txt).

### Wykorzystane narzędzia i zakres analizy

| Narzędzie | Wersja | Typ | Co jest analizowane |
| --- | --- | --- | --- |
| Bandit | `1.9.4` | Linter bezpieczeństwa (SAST) | Kod źródłowy backendu Python w katalogu `app/` |
| `pip-audit` | `2.10.1` | Skaner zależności (SCA) | Zależności produkcyjne i testowe (wraz z przechodnimi) z `requirements-test.txt` (obejmuje `requirements.txt`) |
| Semgrep CE | `1.188.0` | Linter bezpieczeństwa (SAST) | Kod frontendu w katalogu `frontend/` wraz z `frontend/tests/app.spec.ts` (zestawy reguł `p/default` i `p/security-audit`, z wykluczeniem `node_modules`, `dist`, `test-results`, `playwright-report`) |
| `npm audit` | część `npm 10.9.0` (Node.js `22.12.0` w CI) | Skaner zależności (SCA) | Wszystkie zależności frontendu (w tym `dev` i `optional`) z `frontend/package-lock.json` |

### Jak uruchomić analizy lokalnie

Utwórz osobne środowisko i zainstaluj narzędzia z `requirements-security.txt`:

```sh
python -m venv .venv-security
# Linux / macOS / WSL:
.venv-security/bin/python -m pip install -r requirements-security.txt
# Windows (Git Bash / PowerShell — instaluje Bandit i pip-audit; Semgrep wymaga Linux/WSL):
.venv-security/Scripts/python.exe -m pip install -r requirements-security.txt
```

Skanowanie backendu (Bandit + `pip-audit`):

```sh
# Linux / macOS / WSL:
.venv-security/bin/bandit -r app
.venv-security/bin/pip-audit -r requirements-test.txt

# Windows:
.venv-security/Scripts/bandit.exe -r app
.venv-security/Scripts/pip-audit.exe -r requirements-test.txt
```

Skanowanie frontendu — SAST (Semgrep w Linux / macOS / WSL):

```sh
mkdir -p /tmp/semgrep-rules
curl -fsSL https://semgrep.dev/c/p/default -o /tmp/semgrep-rules/default.yml
curl -fsSL https://semgrep.dev/c/p/security-audit -o /tmp/semgrep-rules/security-audit.yml
.venv-security/bin/semgrep scan \
  --error --strict --metrics=off --disable-version-check --no-rewrite-rule-ids \
  --config /tmp/semgrep-rules/default.yml \
  --config /tmp/semgrep-rules/security-audit.yml \
  --exclude node_modules --exclude dist --exclude test-results --exclude playwright-report \
  frontend frontend/tests/app.spec.ts
```

Skanowanie frontendu — SCA (`npm audit`):

```sh
cd frontend
npm ci
npm audit --include=dev --include=optional
```

### Uruchamianie w CI

Wszystkie powyższe kontrole bezpieczeństwa są uruchamiane automatycznie w workflow
[`CI`](.github/workflows/ci.yml) w zadaniu **`Security checks`** przy każdym zdarzeniu
`push` oraz `pull_request` (na tych samych zdarzeniach co testy funkcjonalne).
Wykrycie podatności przez którekolwiek z narzędzi (Bandit, `pip-audit`, Semgrep
z flagą `--error`, `npm audit`) kończy przebieg CI błędem.

### Raporty z kontroli bezpieczeństwa

- Zbiorczy raport bezpieczeństwa (Etap 5): [raport-bezpieczenstwa.md](docs/security/raport-bezpieczenstwa.md)
- Szczegółowe audyty składowe: [backend](docs/security/05-backend.md)
  i [frontend](docs/security/04-frontend.md).

## Baza danych

Aplikacja i testy backendu korzystają z **PostgreSQL** (sterownik
`psycopg2-binary` znajduje się w `requirements.txt`).

### Uruchomienie PostgreSQL w Dockerze (zalecane)

Kontener z bazą tworzy automatycznie obie bazy (`mydesk_db` i `mydesk_test`)
oraz włącza rozszerzenie `btree_gist` (skrypt
[`docker/postgres/init.sql`](docker/postgres/init.sql)):

```sh
docker compose up -d db
```

Po uruchomieniu sprawdź, czy kontener ma status `healthy` (`docker compose ps`).

### Ręczna konfiguracja lokalnego PostgreSQL

Jeśli uruchamiasz PostgreSQL bez Dockera, utwórz użytkownika oraz dwie osobne
bazy danych (aplikacyjną i testową), np. w `psql`:

```sql
CREATE USER mydesk_user WITH PASSWORD 'change_me';
CREATE DATABASE mydesk_db OWNER mydesk_user;
CREATE DATABASE mydesk_test OWNER mydesk_user;
```

Jeśli użytkownik aplikacji nie ma uprawnień superusera, włącz rozszerzenie
`btree_gist` (wymagane przez ograniczenie wykluczające nakładające się
rezerwacje `ex_reservations_no_active_overlap`) w obu bazach jako administrator
PostgreSQL:

```sql
\c mydesk_db
CREATE EXTENSION IF NOT EXISTS btree_gist;

\c mydesk_test
CREATE EXTENSION IF NOT EXISTS btree_gist;
```

Następnie ustaw oba adresy w `.env`:

```env
DATABASE_URL=postgresql+psycopg2://mydesk_user:change_me@localhost:5432/mydesk_db
TEST_DATABASE_URL=postgresql+psycopg2://mydesk_user:change_me@localhost:5432/mydesk_test
```

Tabele, ograniczenia oraz dane startowe (`seed_data`) tworzą się automatycznie
przy starcie backendu. Testy automatycznie czyszczą wyłącznie bazę wskazaną
przez `TEST_DATABASE_URL`.
