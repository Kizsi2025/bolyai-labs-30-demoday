# Védési felkészülés – PÉLDA

> Írd át a saját projektedre: minden PÉLDA és ___ tűnjön el. A bizottság ebből nem kérdez szó szerint, de ha ezekre
> tudtok válaszolni, a védés is menni fog. A párból **mindkettőtöknek** válaszolnia kell.

## Egy mondatban

PÉLDA: A Házirend-kalauz egy ágens, amely a diákok házirendi kérdéseire forrással válaszol, és ha nem tudja, ezt mondja.

## Architektúra

PÉLDA: böngésző → FastAPI (`src/app/api.py`) → szolgáltatás → ágens (eszköz: keresés a tudástárban) → RAG → SQLite.
A nyelvi modell cserélhető: Gemini (OpenAI-kompatibilis végpont) vagy helyi Ollama. Részletesen: docs/ARCHITEKTURA.md.

## Kódbejárás

Ezeket a fájlokat nyitjátok meg, ha a bizottság a kódra kíváncsi (az út a repó gyökeréhez képest):

| Fájl | Miért ezt mutatjuk? | Ki mutatja? |
| --- | --- | --- |
| `src/app/api.py` | PÉLDA: itt látszik az összes végpont és a hibakezelés | ___ |
| `src/app/agens.py` | PÉLDA: az ágenshurok – mikor hív eszközt, mikor válaszol | ___ |
| `tests/test_sajat_agens.py` | PÉLDA: így bizonyítjuk, hogy forrás nélkül nem állít | ___ |

## Várható kérdések

### K: Mi történik, ha a modell nem válaszol?
**Válasz:** PÉLDA: ___
**Ki válaszol:** ___

### K: Honnan tudjátok, hogy a válasz helyes?
**Válasz:** ___
**Ki válaszol:** ___

### K: Melyik részt írta MI, és hogyan ellenőriztétek?
**Válasz:** ___
**Ki válaszol:** ___

### K: Mi kerül az adatbázisba, és mennyi ideig marad ott?
**Válasz:** ___
**Ki válaszol:** ___

### K: Mit csinál a rendszer egy prompt injection kísérletre?
**Válasz:** ___
**Ki válaszol:** ___

### K: Miért ezt a modellt választottátok?
**Válasz:** ___
**Ki válaszol:** ___

### K: Mi volt a legnehezebb hiba, és hogyan találtátok meg?
**Válasz:** ___
**Ki válaszol:** ___

### K: Mit csinálnátok másképp, ha újrakezdenétek?
**Válasz:** ___
**Ki válaszol:** ___

## Amit az MI írt, és amit mi

PÉLDA: ___

## Ha valami elromlik

PÉLDA: lásd a demo.yaml b_terv részét. ___
