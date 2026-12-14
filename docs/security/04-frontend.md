# Audyt bezpieczeństwa frontendu MyDesk

| Ustalenie | Źródło | Status |
| --- | --- | --- |
| Krytyczna podatność serwera deweloperskiego Vite | Komunikat producenta `CVE-2026-140097` | **Naprawiono** w `vite@6.4.6`. Kompilacja i 10/10 testów Playwright przeszły. |

## Ustalenia i decyzje

### Vite — zdalne wykonanie kodu na serwerze deweloperskim

**Źródło i miejsce.** Komunikat producenta `GHSA-p4f5-76q4-ffq7` / `CVE-2026-140097`. Podatna wersja `vite@6.4.5` była zapisana jako zależność deweloperska w [pliku blokady](../../frontend/package-lock.json#L1868).

**Ryzyko.** Producent ocenił podatność jako krytyczną (CVSS 9,1). Dotyczy zdalnego wykonania kodu w procesie serwera deweloperskiego wystawionego do sieci. Standardowe polecenie deweloperskie MyDesk uruchamia serwer na `127.0.0.1`, co ogranicza dostęp w tej konfiguracji. [Komunikat bezpieczeństwa Vite](https://github.com/vitejs/vite/security/advisories/GHSA-p4f5-76q4-ffq7)

**Decyzja i potwierdzenie.** Zaktualizowano Vite do `6.4.6` i podniesiono dolną granicę zakresu do `^6.4.6`. `npm ls vite` potwierdził jedną zainstalowaną wersję `6.4.6`, którą producent wskazał jako poprawioną. `npm run build` i `npm test` przeszły. Ponowny audyt npm dał 0 zgłoszeń, tak samo jak audyt wersji `6.4.5`, więc potwierdzenie poprawki opiera się na wersji w drzewie zależności i komunikacie producenta.

## Zakres i wyniki skanów

| Przebieg | Zakres | Wynik |
| --- | --- | --- |
| Semgrep CE `1.188.0` w WSL | `p/default` i `p/security-audit`, 232 uruchomione reguły, 20 plików z `git ls-files frontend` | 0 zgłoszeń i 0 błędów |
| `npm audit` `11.17.0` | Publiczny rejestr npm, 125 zależności według raportu, w tym zależności deweloperskie i opcjonalne | 0 zgłoszeń przed aktualizacją Vite i po niej, kod wyjścia 0 |

Pierwszy przebieg Semgrep objął 19 plików. Powtórzenie z jawnie wskazanym `frontend/tests/app.spec.ts` objęło wszystkie 20 plików frontendu śledzonych przez Git, co potwierdzono w wyniku JSON. Wyciszenia zgłoszeń nie były używane.

Wynik Semgrep dotyczy wzorców pokrywanych przez wymienione zestawy reguł. Analiza przepływu danych w Semgrep CE działa w obrębie jednej funkcji. Uprawnienia po stronie API i nagłówki wdrożeniowe wymagają osobnej weryfikacji. [Zakres analizy Semgrep CE](https://semgrep.dev/products/semgrep-vs-ce/)

## Dostępne aktualizacje

Wersje z `npm outdated` z dnia audytu. `Wanted` mieści się w zadeklarowanym zakresie, a `Latest` jest wersją oznaczoną jako najnowsza w rejestrze. [Dokumentacja npm outdated](https://docs.npmjs.com/cli/v11/commands/npm-outdated/)

| Pakiet | Wersja początkowa | Wanted | Latest | Decyzja |
| --- | --- | --- | --- | --- |
| `vite` | `6.4.5` | `6.4.6` | `8.4.2` | Wdrożono poprawkę bezpieczeństwa w używanej gałęzi 6.x. |
| `@playwright/test` | `1.64.1` | `1.65.2` | `1.65.2` | Aktualizacja narzędzia testowego poza zakresem poprawek bezpieczeństwa ustalonych w tym audycie. |
| `@types/node` | `22.20.5` | `22.20.7` | `26.6.11` | Deklaracje typów. Audyt nie wykazał potrzeby aktualizacji bezpieczeństwa. |
| `@types/react` | `19.3.0` | `19.3.3` | `19.3.3` | Deklaracje typów. Audyt nie wykazał potrzeby aktualizacji bezpieczeństwa. |
| `@vitejs/plugin-react` | `4.7.0` | `4.7.0` | `6.3.1` | Migracja poza zadeklarowany zakres. Aktualny plugin działa z poprawionym Vite. |
| `lucide-react` | `0.468.0` | `0.468.0` | `1.89.0` | Migracja poza zadeklarowany zakres. Audyt nie wykazał potrzeby aktualizacji bezpieczeństwa. |
| `typescript` | `5.7.3` | `5.7.3` | `7.0.2` | Migracja poza zadeklarowany zakres. Audyt nie wykazał potrzeby aktualizacji bezpieczeństwa. |

## Odtworzenie skanów

### Semgrep z zestawami reguł

Z katalogu głównego repozytorium, w powłoce Bash lub WSL, zapisz reguły i wyniki w katalogu ignorowanym przez Git.

```sh
audit_dir=node_modules/.cache/frontend-audit
mkdir -p "$audit_dir"
curl -fsSL https://semgrep.dev/c/p/default -o "$audit_dir/default.yml"
curl -fsSL https://semgrep.dev/c/p/security-audit -o "$audit_dir/security-audit.yml"
sha256sum "$audit_dir/default.yml" "$audit_dir/security-audit.yml"
semgrep scan --strict --metrics=off --disable-version-check --no-rewrite-rule-ids \
  --config "$audit_dir/default.yml" --config "$audit_dir/security-audit.yml" \
  --exclude node_modules --exclude dist --exclude test-results --exclude playwright-report \
  --json --output "$audit_dir/semgrep-frontend.json" frontend frontend/tests/app.spec.ts
```

Poniższe skróty identyfikują zestawy użyte podczas audytu. Rejestr może z czasem zwrócić ich nowsze wersje.

| Zestaw | SHA-256 |
| --- | --- |
| `p/default` | `43b45d8719a2f40ca83a0b88750ca4bd3583baa9b48380ef9d28d4c51bae966e` |
| `p/security-audit` | `6d2f9a77b0372395072aa859ffd47f57b5851e1511da72a6c1b7ff9898ee1313` |

### Polecenia npm w katalogu `frontend`

```sh
npm ci
npm audit --include=dev --include=optional --json --registry=https://registry.npmjs.org
npm outdated --json --registry=https://registry.npmjs.org
npm ls vite
npm run build
npm test
```

## Integracja z CI i raport zbiorczy

Skanowanie Semgrep (`1.188.0` przypięte w [`requirements-security.txt`](../../requirements-security.txt))
oraz `npm audit` (w ramach `npm 10.9.0` dostarczanego z Node.js `22.12.0`) zostały zintegrowane
z workflow [`CI`](../../.github/workflows/ci.yml) w zadaniu `Security checks` (uruchamianym przy
każdym `push` i `pull_request`). Zbiorczy raport dla całego projektu (frontend + backend) znajduje
się w [raport-bezpieczenstwa.md](raport-bezpieczenstwa.md).
