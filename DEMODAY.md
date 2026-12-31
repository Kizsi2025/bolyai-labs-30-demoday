# 30. blokk – Demo Day I.: bemutató és védés

Ez a csomag a záró projekted repójába kerül, a 29. blokk auditja mellé. A 30. blokkban élőben mutatjátok be a működő
projekteteket a bizottságnak és az osztálynak, utána szóban megvéditek. **A felkészülés a blokk előtt kész legyen:**
a 30. blokk maga a bemutató.

| Fájl | |
| --- | --- |
| `src/app/demo.py`, `foproba_futtat.py` | kész: a forgatókönyv ellenőrzése és lefuttatása, a főpróba-jelentés |
| `demo.yaml` | **a te részed** – a bemutató forgatókönyve (most példa) |
| `docs/VEDES.md` | **a te részed** – felkészülés a védésre (most példa) |
| `docs/FOPROBA.md` | generált – a főpróba jelentése, commitold |
| `tests/test_demo_szerzodes.py` | kész – nem szabad módosítani |

## Az időkeret

| | Idő | Ki |
| --- | --- | --- |
| Bemutató | 5–10 perc (a `demo.yaml`-ban adod meg, a tanár mondja meg a pontos keretet) | mindketten |
| Védés | kb. 5 perc: kérdések a kódról és a döntéseitekről | mindketten |
| Visszajelzés | 1–2 perc: a közönség és a bizottság | – |

A bemutatón **nem kódot írtok**, hanem egy felhasználó útját mutatjátok meg: ki ő, mi a gondja, és hogyan segít neki a
rendszeretek. A kód a védésen kerül elő.

## 1. A csomag bemásolása

```powershell
Expand-Archive ..\bolyai-labs-30-demoday.zip ..\csomag30
Copy-Item ..\csomag30\bolyai-labs-30-demoday\* . -Recurse -Force
python -m pytest -q                   # 5 piros
python foproba_futtat.py
```

## 2. A forgatókönyv: `demo.yaml`

A lépések ugyanúgy néznek ki, mint az `integracio.yaml`-ban (`keres`, `torzs`, `statusz`, `tartalmaz`, `ment`), plusz:

| Mező | |
| --- | --- |
| `ki` | ki mutatja be – a `szerepek` egyike; a lépéseket ketten osszátok el |
| `mondjuk` | egy-két mondat: mit mondasz közben a közönségnek (nem kell szó szerint megtanulni) |
| `mp` | mennyi időt szánsz rá – a nyitással és a zárással együtt férjen bele az `idokeret_perc`-be |
| `hatareset: true` | legalább egy ilyen lépés: mi történik, ha valami nem a terv szerint megy (témán kívüli kérdés, hibás adat, támadás) |

Jó bemutató: **egy felhasználó, egy történet**, 4–6 lépés. A nyitásban (`nyitas_mp`) mondjátok el, kinek és miért
készült; a zárásban (`zaras_mp`), mit tanultatok, és mi lenne a következő lépés. A `b_terv` mondja meg, mit csináltok,
ha élőben valami nem működik – a bizottság nem a hibát pontozza le, hanem azt, ha nincs terv rá.

## 3. Főpróba – kétszer

```powershell
python foproba_futtat.py                                # 1. helyben, kulcs nélkül (LLM_AL=1) – megy-e a forgatókönyv?
python -m uvicorn app.api:app --app-dir src            # 2. a bemutató gépén, ahogy élőben fut – egy másik ablakban
python foproba_futtat.py --url http://127.0.0.1:8000
```

A főpróba ellenőrzi az előkészületeket is: a forgatókönyv formáját, az időtervet, a B-tervet, hogy minden commitolva
van-e, és hogy a bemutatott változaton van-e címke (`v0.8.1-beta` – ugyanaz, mint az API verziója). A címke után a
dokumentáció, a tesztek és a `demo.yaml` még változhat; ha a futó rendszer (`src/`, tudástár, `requirements.txt`)
változik, új verzió és új címke kell. A jelentést (`docs/FOPROBA.md`) commitold és pushold.

Élő modellel a válasz más lesz, mint a demómodellel: a `tartalmaz` legyen olyan, ami mindkettőnél igaz
(pl. a forrás neve, nem egy egész mondat).

## 4. A védés: `docs/VEDES.md`

| Fejezet | |
| --- | --- |
| **Egy mondatban** | mi ez, kinek, mire jó |
| **Architektúra** | a rendszer útja a kéréstől a válaszig, 2–3 mondatban |
| **Kódbejárás** | táblázat: legalább 3 fájl, amit megnyittok, ha a bizottság a kódra kíváncsi – miért ezt, ki mutatja |
| **Várható kérdések** | legalább 8 `### K: …` kérdés, mindegyik alatt `**Válasz:**` és `**Ki válaszol:**` |
| **Amit az MI írt, és amit mi** | őszintén – a MI-napló alapján |
| **Ha valami elromlik** | a B-terv, részletesen |

A párból **mindketten** válaszoljatok: a bizottság mindkettőtöktől kérdez, és a védést egyénileg pontozza.
Ha nem tudod a választ, mondd ki, és mondd el, hol néznéd meg – ez többet ér, mint a találgatás.

## 5. A bemutató napján

- Laptop feltöltve, töltő, HDMI- vagy USB-C-átalakító. Értesítések kikapcsolva (Teams, levelezés).
- A `.env` a te gépeden van, és **soha nem kerül a kivetítőre**: ne nyisd meg, ne mutasd a terminálban.
- A szerver már fut, a böngésző nagyítása 150%, a terminál betűmérete nagy.
- Kéznél: a `demo.yaml` (súgónak), a `docs/VEDES.md`, és a B-terv.
- A Gemini API 18 év felett használható: a bemutatón a projektet a ti kulcsotokkal mutatjátok, a közönség nem
  kérdez közvetlenül a rendszertől (29. blokk).

## 6. Pontozás

A záró projekt és a szóbeli kódvédés a tantárgy értékelésének 40%-a. A bizottság szempontjai (100 pont):

| Szempont | Pont |
| --- | --- |
| **Működő bemutató** – élőben végigfut, van határeset, belefér az időbe, érthető | 25 |
| **Műszaki megvalósítás** – zöld build, architektúra és kódminőség, biztonság | 25 |
| **Szóbeli kódvédés** – kódbejárás, válaszok a kérdésekre (egyénileg pontozva) | 30 |
| **Dokumentáció és megfelelőség** – README, architektúra, megfelelőségi dokumentum, főpróba | 10 |
| **Folyamat** – haladási napló, commitok és hibajegyek, MI-napló | 10 |

A feladatkártya (#30, 5 sprintpont) ettől külön jár: zöld build a Demo Day-szerződéssel (2), a bemutató az időkereten
belül (1), mindketten válaszoltatok a védésen (1), kitöltött napló a visszajelzéssel (1).

## 7. Utána: a napló

A bemutató után, még aznap, a `HALADAS.md` végére:

```markdown
## 30. blokk – Demo Day I.

**Bemutató:** melyik változatot mutattuk (címke), mi ment jól, mi nem.
**Védés:** milyen kérdést kaptunk, mit válaszoltunk – amire nem tudtuk, arra mi a válasz.
**Visszajelzés:** mit mondott a bizottság és a közönség; mit javítunk a 31. blokkig.
```

```powershell
python -m pytest -q
git add .
git commit -m "docs: Demo Day – bemutató és védés (feladatkártya #30)"
git push
```

## Ha elakadsz

- **„a demo.yaml még a példa”** – töröld a `pelda: true` sort, és a `b_terv`-ből a PÉLDA szót.
- **„… nincs a szerepek között”** – a `ki:` pontosan úgy legyen írva, mint a `szerepek` listában.
- **„a tervezett idő több, mint az időkeret”** – húzz ki egy lépést, vagy rövidítsd a nyitást. Egy lépés alatt
  60 másodperc gyorsan elfogy.
- **„A főpróba-jelentés elavult”** – a `demo.yaml` változott, vagy új verzió van: `python foproba_futtat.py`.
- **„nincs címke”** – `git tag v0.8.1-beta` (a verziód), `git push origin v0.8.1-beta`.
- **„a … óta változott a futó rendszer”** – a címke után kód változott: hibajavításként új verzió (`0.8.2-beta`,
  CHANGELOG, `python kiadas_futtat.py`), új címke.
- **„A szerver nem érhető el”** – elindult az `uvicorn`? Ugyanazon a porton? Ha élőben ez történik: B-terv.
- **A doksi-ellenőrző a VEDES.md-ben vagy a FOPROBA.md-ben talál hibát** – maradt `PÉLDA` vagy `___`; a FOPROBA.md-t
  a főpróba újraírja.
