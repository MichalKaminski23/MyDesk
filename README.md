# MyDesk

System rezerwacji biurek i sal konferencyjnych.

## Technologie

- Backend: Python, FastAPI, SQLAlchemy
- Frontend: React, TypeScript, Vite
- Baza danych: SQLite lokalnie, PostgreSQL produkcyjnie

## Wymagania

- Python 3.10+
- Node.js 22.12+ i npm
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
DATABASE_URL=sqlite:///./mydesk.db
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
- 9 scenariuszy bezpieczeństwa z [test_security_authentication.py](tests/test_security_authentication.py),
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

Projekt używa GitHub Actions. 
Workflow znajduje się w [`.github/workflows/run-tests-ci.yml`](.github/workflows/run-tests-ci.yml) i uruchamia się automatycznie po każdym `push` oraz dla `pull requestów`. 
Na runnerze Ubuntu przygotowuje Python 3.12, Node.js 22.12.0 oraz przeglądarkę Chromium wymaganą przez Playwright, a następnie wykonuje `sh ./tests/test-all.sh`, który uruchamia testy backendu i frontendu. 
Nieudany test oznacza nieudany workflow i jest widoczny w GitHub Actions.

### Ciągła integracja (CI)

GitHub Actions uruchamia workflow `run-tests-ci` po zdarzeniach `push`
i `pull_request`. Zadanie `Run tests` działa na Ubuntu
z Pythonem 3.12 i Node.js 22.12.0. Instaluje zależności frontendu przez `npm ci`
oraz Chromium z bibliotekami systemowymi przez `npx playwright install --with-deps chromium`.
Następnie uruchamia `sh ./tests/test-all.sh`. Skrypt instaluje zależności
testowe Pythona i wykonuje najpierw testy backendu, a potem testy Playwright
z podstawionymi odpowiedziami API. [Konfiguracja workflow](https://github.com/MichalKaminski23/MyDesk/blob/main/.github/workflows/run-tests-ci.yml)

W zakładce Actions wybierz
`run-tests-ci`, otwórz przebieg dla swojego commita lub pull requesta i kliknij
`Run tests`, aby zobaczyć logi. Błąd testu kończy zadanie niepowodzeniem.
Jeśli testy backendu się nie powiodą, skrypt kończy działanie przed etapem
frontendu. [Przebiegi w GitHub Actions](https://github.com/MichalKaminski23/MyDesk/actions)

## Baza danych

Lokalnie używany jest SQLite (`mydesk.db`). Aby użyć PostgreSQL, ustaw w `.env`:

```env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/mydesk
```

Sterownik PostgreSQL znajduje się w `requirements.txt`. Przed uruchomieniem
trzeba utworzyć bazę `mydesk`. Dane SQLite nie są automatycznie przenoszone do
PostgreSQL.
