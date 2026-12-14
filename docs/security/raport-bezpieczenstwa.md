# Raport z kontroli bezpieczeństwa — MyDesk (Etap 5)

Zbiorczy raport bezpieczeństwa aplikacji **MyDesk** opracowany na podstawie audytu frontendu
([04-frontend.md](04-frontend.md)), audytu backendu ([05-backend.md](05-backend.md))
oraz integracji narzędzi SAST i SCA z pipelinem CI ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)).

## 1. Zakres i podsumowanie wyników skanowania

| Obszar | Narzędzie | Wersja | Zakres skanowania | Wynik przed poprawkami | Wynik po poprawkach |
| --- | --- | --- | --- | --- | --- |
| Backend (SAST) | Bandit | `1.9.4` | 24 pliki Python w `app/` (948 LOC) | 3 zgłoszenia (fałszywe alarmy), 0 błędów | 0 nieobsłużonych zgłoszeń (3 punktowo wyciszone `# nosec`), kod wyjścia `0` |
| Backend (SCA) | `pip-audit` | `2.10.1` | `requirements-test.txt` (obejmuje `requirements.txt` i zależności testowe wraz z przechodnimi) | 15 unikalnych podatności (29 wpisów w 4 pakietach) | 0 zgłoszeń (`requirements.txt` i `requirements-test.txt`), kod wyjścia `0` |
| Frontend (SAST) | Semgrep CE | `1.188.0` | 20 plików z `frontend/` wraz z `frontend/tests/app.spec.ts` (`p/default`, `p/security-audit`) | 0 zgłoszeń, 0 błędów | 0 zgłoszeń, kod wyjścia `0` |
| Frontend (SCA) | `npm audit` | `11.17.0` (audyt lokalny) / `10.9.0` (Node.js `22.12.0` w CI) | 125 zależności w `frontend/package-lock.json` (`dev` + `optional`) | 0 zgłoszeń (dodatkowo wykryto `CVE-2026-140097` w `vite@6.4.5` przez przegląd `npm outdated` i advisory producenta) | 0 zgłoszeń, `vite@6.4.6` potwierdzone przez `npm ls vite`, kod wyjścia `0` |

Wersje narzędzi Pythonowych (Bandit, `pip-audit`, Semgrep) zostały przypięte w pliku
[`requirements-security.txt`](../../requirements-security.txt).

## 2. Zestawienie wszystkich zgłoszeń i ustaleń

Poniższa tabela zbiera wszystkie zgłoszenia narzędzi SAST i SCA dla backendu i frontendu
(w tym krytyczną podatność Vite zidentyfikowaną w ramach audytu zależności frontendu).

| Narzędzie | Identyfikator | Miejsce występowania | Opis ryzyka | Podjęta decyzja | Sposób weryfikacji |
| --- | --- | --- | --- | --- | --- |
| `pip-audit` | `PYSEC-2026-3036` / `CVE-2026-53539` | `python-multipart==0.0.20` (`requirements.txt`) | Kwadratowy koszt CPU parsowania pól `application/x-www-form-urlencoded` rozdzielonych średnikiem (DoS); parser dostępny na publicznym endpoincie logowania (`OAuth2PasswordRequestForm`). | Aktualizacja `python-multipart` do `0.0.31` (poprawka od `0.0.30`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń); testy backendu i integracyjne przechodzą. |
| `pip-audit` | `PYSEC-2026-3037` / `CVE-2026-53538` | `python-multipart==0.0.20` (`requirements.txt`) | Odmienna interpretacja średnika jako separatora pól względem standardu WHATWG może umożliwić przemycanie parametrów formularza (HTTP Parameter Pollution). | Aktualizacja `python-multipart` do `0.0.31` (poprawka od `0.0.30`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń); testy logowania i integracyjne przechodzą. |
| `pip-audit` | `PYSEC-2026-3038` / `CVE-2026-40347` | `python-multipart==0.0.20` (`requirements.txt`) | Nadmierne zużycie CPU przez nieefektywne parsowanie preambuły i epilogu w żądaniach `multipart/form-data` (DoS). | Aktualizacja `python-multipart` do `0.0.31` (poprawka od `0.0.26`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń); testy backendu przechodzą. |
| `pip-audit` | `PYSEC-2026-3039` / `CVE-2026-42561` | `python-multipart==0.0.20` (`requirements.txt`) | Brak limitu liczby i rozmiaru nagłówków części multipart umożliwiał wyczerpanie CPU podczas parsowania (DoS). | Aktualizacja `python-multipart` do `0.0.31` (poprawka od `0.0.27`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń); testy backendu przechodzą. |
| `pip-audit` | `PYSEC-2026-1852` / `CVE-2026-24486` | `python-multipart==0.0.20` (`requirements.txt`) | Path Traversal (zapis pliku poza katalog docelowy) przy niestandardowych opcjach `UPLOAD_DIR` i `UPLOAD_KEEP_FILENAME=True`. MyDesk nie używa tych opcji. | Aktualizacja `python-multipart` do `0.0.31` (poprawka od `0.0.22`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-3040` / `CVE-2026-53540` | `python-multipart==0.0.20` (`requirements.txt`) | Ujemny nagłówek `Content-Length` w `parse_form()` powodował nieograniczony odczyt strumienia do pamięci. MyDesk używa parsera ASGI FastAPI, nie `parse_form()`. | Aktualizacja `python-multipart` do `0.0.31` (wersja z poprawką). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-249` / `CVE-2026-54283` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | Limity `max_fields` i `max_part_size` były ignorowane dla formularzy `application/x-www-form-urlencoded`, umożliwiając blokowanie pętli zdarzeń i wyczerpanie pamięci (DoS) na endpoincie `/api/auth/login`. | Aktualizacja `fastapi` do `0.135.0` oraz jawne przypięcie `starlette==1.3.1` w `requirements.txt`. | Ponowny `pip-audit` (0 zgłoszeń) + nowy test regresji `test_security_authentication_login_rejects_excessive_form_fields_and_size` potwierdzający kod `400` dla 1001 pól i pola > 1 MiB. |
| `pip-audit` | `PYSEC-2026-1941` / `CVE-2025-54121` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | Zapis dużego pliku multipart na dysk mógł synchronicznie blokować główną pętlę zdarzeń (DoS). | Aktualizacja `fastapi` do `0.135.0` i jawne przypięcie `starlette==1.3.1` (poprawka od `0.47.2`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń); testy integracyjne przechodzą. |
| `pip-audit` | `PYSEC-2026-1942` / `CVE-2025-62727` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | Kwadratowa złożoność parsowania nagłówka HTTP `Range` w `FileResponse` / `StaticFiles` (DoS). Backend MyDesk nie serwuje plików tymi klasami. | Aktualizacja `fastapi` do `0.135.0` i jawne przypięcie `starlette==1.3.1` (poprawka od `0.49.1`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-161` / `CVE-2026-48710` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | Brak walidacji nagłówka `Host` przy odtwarzaniu `request.url` mógł prowadzić do obejścia kontroli autoryzacyjnych opartych na ścieżce URL. MyDesk opiera autoryzację o JWT i rolę użytkownika. | Aktualizacja `fastapi` do `0.135.0` i jawne przypięcie `starlette==1.3.1` (poprawka od `1.0.1`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-248` / `CVE-2026-54282` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | Ścieżka żądania bez początkowego `/` mogła zmienić host odtworzonego `request.url`. Brak decyzji autoryzacyjnych opartych na `request.url` w MyDesk. | Aktualizacja `fastapi` do `0.135.0` i jawne przypięcie `starlette==1.3.1` (poprawka od `1.3.0`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-2280` / `CVE-2026-48817` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | Nietypowa metoda HTTP mogła wywołać metodę pomocniczą klasy `HTTPEndpoint`. MyDesk używa routerów FastAPI, nie `HTTPEndpoint`. | Aktualizacja `fastapi` do `0.135.0` i jawne przypięcie `starlette==1.3.1` (poprawka od `1.1.0`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-2281` / `CVE-2026-48818` | `starlette==0.45.3` (zależność `fastapi==0.115.8`) | `StaticFiles` na Windows przy ścieżce UNC mogło zainicjować połączenie SMB i ujawnić poświadczenia NTLMv2 (SSRF). Backend nie montuje `StaticFiles`. | Aktualizacja `fastapi` do `0.135.0` i jawne przypięcie `starlette==1.3.1` (poprawka od `1.1.0`). | Ponowny skan `pip-audit -r requirements.txt` (0 zgłoszeń). |
| `pip-audit` | `PYSEC-2026-4298` / `CVE-2026-85394` | `python-jose==3.5.0` (`requirements.txt`) | Możliwość pomylenia klucza publicznego DER z sekretem HMAC przy braku jawnego ograniczenia algorytmów (brak naprawionej wersji `python-jose`). | Migracja z `python-jose[cryptography]==3.5.0` na `PyJWT[crypto]==2.15.1` w `requirements.txt`, [app/security.py](../../app/security.py) i testach; zachowano jawną listę algorytmów. | Ponowny `pip-audit` (brak `python-jose`, 0 zgłoszeń) + nowy test `test_security_authentication_invalid_tokens_are_rejected` (6 wariantów odrzucanych kodem `401`) oraz weryfikacja zgodności tokenu HS256. |
| `pip-audit` | `PYSEC-2026-1325` / `CVE-2024-23342` | `ecdsa==0.19.2` (zależność przechodnia `python-jose==3.5.0`) | Atak czasowy Minerva na podpisy P-256 mogący ujawnić klucz prywatny (brak planowanej poprawki w `ecdsa`). MyDesk używa HMAC (`HS256`), nie ECDSA. | Usunięcie zależności z drzewa projektu poprzez migrację z `python-jose` na `PyJWT[crypto]==2.15.1`. | Ponowny `pip-audit -r requirements.txt` potwierdza brak pakietu `ecdsa` i 0 zgłoszeń. |
| Bandit | `B608` (MEDIUM / LOW) | [app/database.py:19](../../app/database.py#L19) (`:36` z `# nosec B608`) | Potencjalny SQL injection przez interpolację f-stringa w zapytaniu DDL PostgreSQL. | Uzasadniony fałszywy alarm — punktowo wyciszono wyłącznie to zgłoszenie (`# nosec B608`), bez wyłączania reguły globalnie. Interpolowana wartość `constraint_name` jest lokalną stałą tekstową (`ex_reservations_no_active_overlap`); funkcja nie przyjmuje danych użytkownika. | Przegląd kodu + ponowne uruchomienie `bandit -r app` (0 nieobsłużonych zgłoszeń, kod wyjścia `0`, `nosec` odnotowane w metrykach). |
| Bandit | `B608` (MEDIUM / LOW) | [app/models/reservation_model.py:32](../../app/models/reservation_model.py#L32) (`:46` z `# nosec B608`) | Potencjalny SQL injection przez interpolację f-stringa przy tworzeniu triggerów SQLite. | Uzasadniony fałszywy alarm — punktowo wyciszono wyłącznie to zgłoszenie (`# nosec B608`), bez wyłączania reguły globalnie. Zmienne `operation` i `exclude_self` pochodzą wyłącznie ze stałej krotki `("INSERT", "UPDATE")` i dwóch stałych literałów; dane użytkownika nie trafiają do SQL. | Przegląd kodu + ponowne uruchomienie `bandit -r app` (kod wyjścia `0`) + testy integracyjne ograniczeń SQLite przechodzą. |
| Bandit | `B105` (LOW / MEDIUM) | [app/services/auth_service.py:41](../../app/services/auth_service.py#L41) | Podejrzenie hasła wpisanego na stałe w kodzie (`"token_type": "bearer"`). | Uzasadniony fałszywy alarm — punktowo wyciszono wyłącznie to zgłoszenie (`# nosec B105`). Wartość `"bearer"` to publiczna nazwa schematu OAuth2, nie sekret ani hasło. | Przegląd kodu + ponowne uruchomienie `bandit -r app` (kod wyjścia `0`) + testy logowania przechodzą. |
| Przegląd zależności (`npm outdated` + advisory producenta; `npm audit`: 0 zgłoszeń) | `CVE-2026-140097` / `GHSA-p4f5-76q4-ffq7` | `vite@6.4.5` ([frontend/package-lock.json:1868](../../frontend/package-lock.json#L1868)) | Krytyczna podatność RCE (CVSS 9,1) na serwerze deweloperskim Vite wystawionym do sieci (domyślnie MyDesk nasłuchuje lokalnie na `127.0.0.1`, co ogranicza ekspozycję). | Aktualizacja `vite` do `6.4.6` i podniesienie minimalnej wersji w `frontend/package.json` do `^6.4.6`. | `npm ls vite` potwierdza pojedynczą wersję `6.4.6`; `npm audit` zwraca 0 zgłoszeń; `npm run build` oraz 10/10 testów Playwright przechodzą. |

## 3. Uzasadnienie wyciszeń w narzędziach bezpieczeństwa

Zgodnie z zasadą niewyciszania całych klas ostrzeżeń nie skonfigurowano globalnych
wyjątków w Bandicie, Semgrepie, `pip-audit` ani `npm audit`. W kodzie backendu
dodano wyłącznie **3 punktowe adnotacje `# nosec`** (ze wskazaniem konkretnego
identyfikatora reguły) dla potwierdzonych fałszywych alarmów Bandita, aby umożliwić
egzekwowanie zerowej liczby nieobsłużonych ostrzeżeń w CI:

1. [app/database.py:36](../../app/database.py#L36) — `# nosec B608`: stała nazwa ograniczenia `ex_reservations_no_active_overlap` w DDL PostgreSQL, brak danych wejściowych z zewnątrz.
2. [app/models/reservation_model.py:46](../../app/models/reservation_model.py#L46) — `# nosec B608`: stałe nazwy operacji `INSERT`/`UPDATE` w definicji triggerów SQLite, brak danych użytkownika.
3. [app/services/auth_service.py:41](../../app/services/auth_service.py#L41) — `# nosec B105`: nazwa schematu OAuth2 (`"bearer"`), a nie poświadczenie.

Wprowadzenie danych pochodzących od użytkownika do któregokolwiek z powyższych miejsc
wymaga ponownej analizy i usunięcia wyciszenia.

## 4. Integracja z pipelinem CI

Kontrola bezpieczeństwa jest częścią workflow [`CI`](../../.github/workflows/ci.yml)
(zmieniono nazwę z wcześniejszego `run-tests-ci`, aby odzwierciedlała pełny zakres
testów i skanów bezpieczeństwa). Workflow uruchamia się przy każdym zdarzeniu `push`
oraz `pull_request` i wykonuje równolegle dwa zadania:

- **`Run tests`** — testy backendu (`unittest`, 56 testów) oraz frontendu (Playwright, 10 testów).
- **`Security checks`** — instaluje narzędzia z [`requirements-security.txt`](../../requirements-security.txt) i uruchamia kolejno:
  1. `bandit -r app` (SAST backendu),
  2. `pip-audit -r requirements-test.txt` (SCA backendu — zależności produkcyjne z `requirements.txt` oraz testowe z `requirements-test.txt`),
  3. `semgrep scan --error --strict ... frontend frontend/tests/app.spec.ts` z zestawami `p/default` i `p/security-audit` (SAST frontendu),
  4. `npm ci` i `npm audit --include=dev --include=optional` w katalogu `frontend` na Node.js `22.12.0` / `npm 10.9.0` (SCA frontendu).

Każde nieobsłużone znalezisko lub podatność przerywa zadanie `Security checks` kodem błędu.

## 5. Materiały źródłowe i dowody wykonania

- Audyt frontendu (osoba 1): [docs/security/04-frontend.md](04-frontend.md)
- Audyt backendu (osoba 2): [docs/security/05-backend.md](05-backend.md)
- Surowe raporty JSON backendu (przed i po zmianach): [docs/security/backend-audit/](backend-audit/)
- Zależności narzędzi bezpieczeństwa: [requirements-security.txt](../../requirements-security.txt)
- Konfiguracja CI: [.github/workflows/ci.yml](../../.github/workflows/ci.yml)
