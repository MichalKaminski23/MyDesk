# Audyt bezpieczeństwa backendu MyDesk

Audyt z 13.12.2026 dla issue #41, na podstawie `main` (`63be790`), zaktualizowany
podczas integracji z pipelinem CI ([`.github/workflows/ci.yml`](../../.github/workflows/ci.yml)).
Usunięto z drzewa zależności 15 różnych zgłoszonych podatności.
Ponowny `pip-audit` (zarówno dla `requirements.txt`, jak i `requirements-test.txt`)
nie zgłasza znanych podatności. Trzy zgłoszenia Bandit potwierdzono jako uzasadnione
fałszywe alarmy i podczas integracji z CI wyciszono wyłącznie te 3 pojedyncze miejsca
(`# nosec B608`, `# nosec B105`), bez wyłączania reguł globalnie. Zbiorczy raport dla
całego projektu znajduje się w [raport-bezpieczenstwa.md](raport-bezpieczenstwa.md).

## Zakres i wyniki

| Narzędzie | Zakres | Przed zmianami | Po zmianach |
| --- | --- | --- | --- |
| Bandit 1.9.4 | Wszystkie 24 pliki Python w `app`, 948 linii kodu | 3 zgłoszenia, 0 błędów skanowania | 0 nieobsłużonych zgłoszeń (3 punktowo wyciszone `# nosec`), kod wyjścia `0` |
| pip-audit 2.10.1, serwis PyPI | `requirements.txt` oraz `requirements-test.txt` (z zależnościami przechodnimi i dodatkami) | 34 pakiety, 29 wpisów w 4 pakietach | 0 zgłoszeń (`requirements.txt` i `requirements-test.txt`), kod wyjścia `0` |

Wynik pip-audit zawierał powtórzone identyfikatory: 29 wpisów odpowiada
15 różnym podatnościom. Wyniki JSON zapisano w [backend-audit](backend-audit/).
Skan zależności dotyczy rozwiązania wymagań dla Windows i Pythona 3.12.10;
zależności specyficzne dla innych systemów wymagają audytu na tych systemach.

## Podatności zależności — pip-audit

Największe znaczenie dla tej aplikacji mają błędy parsowania formularzy:
publiczny endpoint logowania korzysta z `OAuth2PasswordRequestForm`
w [auth_router.py](../../app/routers/auth_router.py#L26), przed sprawdzeniem
hasła i limitem błędnych prób. Podatności dotyczące plików lub kluczy
asymetrycznych wymagają dodatkowych warunków, których nie stwierdzono w tej konfiguracji.

### Parsery formularzy — ryzyko utraty dostępności

Miejsca występowania: `python-multipart==0.0.20` oraz `starlette==0.45.3`
(pośrednio przez `fastapi==0.115.8`). Identyfikatory PYSEC i aliasy pochodzą
z raportu pip-audit.

| Identyfikator | Pakiet | Ryzyko i zastosowanie w MyDesk | Decyzja |
| --- | --- | --- | --- |
| PYSEC-2026-3036 / CVE-2026-53539 | python-multipart | Kwadratowy koszt przetwarzania pól rozdzielonych średnikiem; parser formularza logowania jest dostępny bez uwierzytelnienia. | Aktualizacja do 0.0.31; poprawka od 0.0.30. |
| PYSEC-2026-3037 / CVE-2026-53538 | python-multipart | Odmienna interpretacja średnika niż przez standardowe parsery może umożliwić przemycanie pól formularza. | Aktualizacja do 0.0.31; poprawka od 0.0.30. |
| PYSEC-2026-3038 / CVE-2026-40347 | python-multipart | Nadmierne zużycie CPU przez preambułę lub epilog multipart. | Aktualizacja do 0.0.31; poprawka od 0.0.26. |
| PYSEC-2026-3039 / CVE-2026-42561 | python-multipart | Nagłówki części multipart bez odpowiednich limitów mogą obciążyć parser. | Aktualizacja do 0.0.31; poprawka od 0.0.27. |
| PYSEC-2026-249 / CVE-2026-54283 | starlette | Limity liczby i wielkości pól były ignorowane dla formularzy URL-encoded, co pozwalało zajmować CPU i pamięć. | Aktualizacja do 1.3.1, wersji z poprawką. |
| PYSEC-2026-1941 / CVE-2025-54121 | starlette | Zapis dużego pliku multipart na dysk mógł blokować pętlę zdarzeń. Brak endpointu przesyłania plików nie zastępuje poprawki parsera. | Aktualizacja do 1.3.1; poprawka od 0.47.2. |

Weryfikacja: ponowny pip-audit nie zawiera tych identyfikatorów. Nowy test
`test_security_authentication_login_rejects_excessive_form_fields_and_size`
potwierdza odpowiedź `400` dla 1001 pól i pojedynczego pola ponad 1 MiB
w rzeczywistym endpointzie logowania. Test integracyjny potwierdza poprawne logowanie.
Nie wykonywano obciążeniowego ataku DoS; testy regresji nie odtwarzają każdego wariantu CVE.

[Komunikat Starlette o limitach pól](https://github.com/Kludex/starlette/security/advisories/GHSA-82w8-qh3p-5jfq),
[komunikat python-multipart o koszcie parsowania](https://github.com/Kludex/python-multipart/security/advisories/GHSA-5rvq-cxj2-64vf).

### Pozostałe podatności — ekspozycja zależna od konfiguracji

| Identyfikator | Miejsce przed zmianą | Ryzyko i ocena zastosowania | Decyzja i weryfikacja |
| --- | --- | --- | --- |
| PYSEC-2026-1852 / CVE-2026-24486 | python-multipart 0.0.20 | Zapis pliku poza katalogiem przy `UPLOAD_DIR` i `UPLOAD_KEEP_FILENAME=True`. Projekt nie ustawia tych opcji. | Aktualizacja do 0.0.31, poprawka od 0.0.22; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-3040 / CVE-2026-53540 | python-multipart 0.0.20 | Ujemny Content-Length powodował nieograniczony odczyt przez `parse_form()`. MyDesk nie wywołuje tego API; FastAPI używa parsera ASGI. | Aktualizacja do 0.0.31 z poprawką; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-1942 / CVE-2025-62727 | starlette 0.45.3 | Nagłówek Range może obciążyć obsługę plików. Backend nie używa FileResponse ani StaticFiles. | Aktualizacja do 1.3.1, poprawka od 0.49.1; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-161 / CVE-2026-48710 | starlette 0.45.3 | Rozbieżna interpretacja Host i ścieżki URL może obchodzić kontrole oparte na odtworzonym URL. Autoryzacja MyDesk korzysta z JWT i danych użytkownika. | Aktualizacja do 1.3.1, poprawka od 1.0.1; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-248 / CVE-2026-54282 | starlette 0.45.3 | Ścieżka bez początkowego `/` może zmienić host odtworzonego URL; brak takich decyzji autoryzacyjnych w MyDesk. | Aktualizacja do 1.3.1, poprawka od 1.3.0; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-2280 / CVE-2026-48817 | starlette 0.45.3 | Nietypowa metoda HTTP może wywołać pomocniczą metodę klasy HTTPEndpoint. Projekt używa routerów FastAPI, nie takich klas. | Aktualizacja do 1.3.1, poprawka od 1.1.0; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-2281 / CVE-2026-48818 | starlette 0.45.3 | StaticFiles na Windows może nawiązać połączenie SMB i ujawnić dane NTLM przez ścieżkę UNC. Backend nie montuje StaticFiles. | Aktualizacja do 1.3.1, poprawka od 1.1.0; brak zgłoszenia po ponownym skanie. |
| PYSEC-2026-4298 / CVE-2026-85394 | python-jose 3.5.0 | Możliwość pomylenia klucza publicznego DER z sekretem HMAC. W konfiguracji HS256 i jawnej liście algorytmów nie stwierdzono tej ścieżki. | Brak wskazanej poprawionej wersji; zastąpiono bibliotekę PyJWT 2.15.1 z dodatkiem crypto. python-jose nie występuje w rozwiązaniu wymagań po zmianie; testy JWT i logowania przechodzą. |
| PYSEC-2026-1325 / CVE-2024-23342 | ecdsa 0.19.2, przez python-jose | Atak czasowy na podpisy P-256 może ujawnić klucz. Konfiguracja MyDesk używa HMAC, nie podpisywania ECDSA. | Brak wskazanej poprawki; usunięto zależność przez migrację JWT. ecdsa nie występuje w rozwiązaniu wymagań po zmianie. |

[Zgłoszenie python-jose](https://github.com/advisories/GHSA-3qf3-8w2g-rqmx),
[komunikat ecdsa](https://github.com/tlsfuzzer/python-ecdsa/security/advisories/GHSA-wj6h-64fc-37mp).
Pełne opisy i aliasy wszystkich zgłoszeń zawiera
[pip-audit-before.json](backend-audit/pip-audit-before.json).

## Bandit — fałszywe alarmy

| Identyfikator i ocena narzędzia | Miejsce | Potencjalne ryzyko | Decyzja i sposób sprawdzenia |
| --- | --- | --- | --- |
| B608, MEDIUM, confidence LOW | [app/database.py:19](../../app/database.py#L19) (`:36` `# nosec B608`) | SQL injection przy interpolacji tekstu. | Fałszywy alarm: `constraint_name` jest lokalną stałą `ex_reservations_no_active_overlap`. Funkcja nie przyjmuje danych użytkownika; sprawdzono wszystkie interpolowane wartości. Punktowo wyciszono pod CI (`# nosec B608`). |
| B608, MEDIUM, confidence LOW | [app/models/reservation_model.py:32](../../app/models/reservation_model.py#L32) (`:46` `# nosec B608`) | SQL injection w tworzeniu triggerów SQLite. | Fałszywy alarm: `operation` pochodzi wyłącznie z krotki INSERT/UPDATE, a `exclude_self` z dwóch stałych tekstów. Dane rezerwacji nie trafiają do tekstu SQL. Testy integracyjne ograniczeń SQLite przechodzą. Punktowo wyciszono pod CI (`# nosec B608`). |
| B105, LOW, confidence MEDIUM | [app/services/auth_service.py:41](../../app/services/auth_service.py#L41) (`# nosec B105`) | Hasło zapisane w kodzie. | Fałszywy alarm: `token_type: bearer` to publiczna nazwa schematu uwierzytelniania, nie poświadczenie. Token jest generowany osobno, a hasła są haszowane bcrypt. Sprawdzono użycie odpowiedzi i testy logowania. Punktowo wyciszono pod CI (`# nosec B105`). |

Podczas początkowego audytu (wyniki w `backend-audit/bandit-after.json`) Bandit zwracał kod `1`
z powodu tych trzech wpisów. Podczas integracji z CI dodano wyłącznie 3 punktowe adnotacje
`# nosec` ze wskazaniem konkretnego identyfikatora reguły (`B608`, `B105`), bez globalnego
pomijania reguł ani wyjątków `pip-audit`, dzięki czemu `bandit -r app` kończy się kodem `0`.
Ponownej oceny wymaga wprowadzenie danych z zewnątrz do wymienionych zapytań.

## Aktualizacje i zgodność

Wybrano zgodny zestaw FastAPI 0.135.0, Starlette 1.3.1 i python-multipart 0.0.31,
który usuwa zgłoszone podatności i zachowuje wymaganie Python 3.10+.
Nowsze główne wydania zależności wymagają osobnej migracji.
Starlette przypięto jawnie, aby nowa instalacja nie wróciła do podatnej wersji.

Stan oficjalnego rejestru PyPI z dnia audytu:

| Pakiet | Po zmianach | Najnowsza wersja | Decyzja |
| --- | --- | --- | --- |
| fastapi | 0.135.0 | 0.168.0 | Wdrożono zgodną wersję; najnowsza wymaga Pythona 3.11+. |
| starlette | 1.3.1 | 1.10.0 | Wdrożono poprawki; najnowsza wymaga Pythona 3.11+. |
| python-multipart | 0.0.31 | 0.0.34 | Wdrożono poprawki; najnowsza wymaga Pythona 3.11+. |
| PyJWT | 2.15.1 | 2.15.1 | Zastępuje python-jose; zachowano jawną listę dozwolonych algorytmów. |
| uvicorn | 0.34.0 | 0.56.0 | Brak zgłoszeń audytu; najnowsza wymaga Pythona 3.11+. |
| pydantic | 2.10.6 | 2.14.4 | Brak zgłoszeń audytu; pozostawiono używaną wersję. |
| pydantic-settings | 2.8.0 | 2.16.4 | Brak zgłoszeń audytu; najnowsza wymaga Pythona 3.11+. |
| email-validator | 2.2.0 | 2.4.0 | Brak zgłoszeń audytu; aktualizacja funkcjonalna poza zakresem. |
| sqlalchemy | 2.0.38 | 2.1.10 | Brak zgłoszeń audytu; najnowsza wymaga Pythona 3.11+. |
| psycopg2-binary | 2.9.10 | 2.9.13 | Brak zgłoszeń audytu; pozostawiono sterownik. |
| passlib | 1.7.4 | 1.9.6 | Brak zgłoszeń audytu; migracja haszowania poza zakresem. |
| bcrypt | 4.0.1 | 5.1.0 | Brak zgłoszeń audytu; zachowano zestaw zgodny z używanym passlib. |

Wersje sprawdzono przez `https://pypi.org/pypi/<pakiet>/json`.
Wynik zachowano w [available-updates.json](backend-audit/available-updates.json).

## Weryfikacja zmian

- 56 testów backendu: wynik OK, w tym logowanie, uprawnienia, integralność rezerwacji i nowe regresje.
- Poprawne JWT są akceptowane; wygasłe, źle podpisane, z innym algorytmem, bez podpisu, bez `sub` i uszkodzone są odrzucane kodem 401.
- Osobno sprawdzono odczyt przez PyJWT tokenu HS256 wystawionego przez poprzednie python-jose, z tym samym kluczem i niewygasłym `exp`: zgodność zachowana.
- Test integracyjny frontend–FastAPI: dostępność, logowanie, tworzenie, edycja, anulowanie i rezerwacje cykliczne przeszły.
- `pip check`: brak niespełnionych wymagań.
- Testy bazy dotyczą SQLite; nie wykonywano testów z serwerem PostgreSQL.

Przy aktualizacji istniejącej instalacji należy odtworzyć środowisko z wymagań:
`pip install -r` sam nie usuwa dawnych, już nieużywanych pakietów python-jose i ecdsa.
Wynik bez podatności dotyczy aktualnego drzewa wymagań, nie dowolnego starego środowiska.
Skany nie stanowią potwierdzenia braku wszystkich możliwych podatności.

## Odtworzenie

Z katalogu repozytorium utwórz osobne środowisko i zainstaluj narzędzia z
[`requirements-security.txt`](../../requirements-security.txt):

```sh
python -m venv .venv-security
# Windows: .venv-security/Scripts/python.exe; Linux: .venv-security/bin/python
.venv-security/Scripts/python.exe -m pip install -r requirements-security.txt
.venv-security/Scripts/python.exe -m bandit -r app -f json -o bandit.json
.venv-security/Scripts/python.exe -m pip_audit -r requirements-test.txt -f json -o pip-audit.json
```
