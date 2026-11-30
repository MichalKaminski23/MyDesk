# Weryfikacja CI — #35

Gałąź: `wojtek/ci-verification`. Testowy PR: [#39](https://github.com/MichalKaminski23/MyDesk/pull/39).

Zakres: automatyczny start po pushu i otwarciu PR, poprawny przebieg testów,
kontrolowany błąd testu oraz ponowny poprawny przebieg po jego usunięciu.

## Wyniki

| Zmiana | Zdarzenie | Wynik | Przebieg |
| --- | --- | --- | --- |
| `dbb6c45` | push | success | [46530216616](https://github.com/MichalKaminski23/MyDesk/actions/runs/46530216616) |
| `dbb6c45` | pull_request (otwarcie PR) | success | [46530230547](https://github.com/MichalKaminski23/MyDesk/actions/runs/46530230547) |
| `7b5244e` | push | failure | [46530530982](https://github.com/MichalKaminski23/MyDesk/actions/runs/46530530982) |
| `7b5244e` | pull_request (aktualizacja PR) | failure | [46530536958](https://github.com/MichalKaminski23/MyDesk/actions/runs/46530536958) |
| `cc11c17` | pull_request (przywrócona asercja) | success | [46530801553](https://github.com/MichalKaminski23/MyDesk/actions/runs/46530801553) |
| `cc11c17` | push (przywrócona asercja) | success | [46530792334](https://github.com/MichalKaminski23/MyDesk/actions/runs/46530792334) |

W poprawnych przebiegach przeszły 54 testy backendu i 10 testów frontendu.

W teście `test_integration_security_list_reservations_without_authentication_returns_401`
tymczasowo zmieniono oczekiwany status z `401` na `200`. CI wykazało dokładnie jeden
błąd: `AssertionError: 401 != 200`, a krok testów zakończył się kodem `1`.

Zmianę wycofano w commicie `cc11c17`. Testy i kod aplikacji są identyczne z `main`.
Testowy PR nie jest przeznaczony do scalania.
