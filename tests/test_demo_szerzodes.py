"""A záró projekt Demo Day-szerződése (30. blokk). Nem a projekted témáját nézi, hanem azt, hogy felkészültetek-e a
bemutatóra és a védésre: a forgatókönyv végigfut a teljes rendszeren, a főpróba megtörtént és dokumentált,
a védési felkészülés kész, és a napló rögzíti, hogyan ment.
Hogy a bemutató jó-e, azt a bizottság dönti el – a teszt csak azt, hogy minden megvan hozzá.
NE módosítsd – ha valami nem illik a projektedhez, beszéld meg a tanárral."""
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import api, demo
from app.adatbazis import Adatbazis

ROOT = Path(__file__).resolve().parent.parent
VEDES_FEJEZETEK = ["Egy mondatban", "Architektúra", "Kódbejárás", "Várható kérdések", "Amit az MI írt", "Ha valami elromlik"]
MIN_KERDES, MIN_FAJL = 8, 3


@pytest.fixture(scope="module")
def adat():
    f = ROOT / "demo.yaml"
    assert f.exists(), "Hiányzik a demo.yaml – a csomagban van egy példa (DEMODAY.md)."
    return demo.betolt(f)


@pytest.fixture
def kliens(monkeypatch):
    """A teljes rendszer, ahogy fut – friss, üres adatbázissal és a kulcs nélküli demómodellel (LLM_AL=1)."""
    monkeypatch.setenv("LLM_AL", "1")
    if hasattr(api.get_llm, "cache_clear"):
        api.get_llm.cache_clear()
    db = Adatbazis(":memory:")
    api.app.dependency_overrides = {api.get_db: lambda: db}
    with TestClient(api.app) as k:
        yield k
    api.app.dependency_overrides = {}
    if hasattr(api.get_llm, "cache_clear"):
        api.get_llm.cache_clear()


def fejezet(t: str, cim: str) -> str:
    m = re.search(rf"^## [^\n]*{re.escape(cim)}[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    return m[1] if m else ""


# ---------------------------------------------------------------- forgatókönyv
def test_demo_forgatokonyv(adat):
    hibak = demo.forma_hibak(adat)
    assert not hibak, "A demo.yaml:\n" + "\n".join(f"- {h}" for h in hibak)
    assert "PÉLDA" not in (ROOT / "demo.yaml").read_text(encoding="utf-8"), "A demo.yaml-ban maradt PÉLDA (pl. a b_terv-ben)."


def test_a_bemutato_vegigfut_a_teljes_rendszeren(adat, kliens):
    eredmenyek = demo.lepesek_futtatasa(kliens, adat)
    hibak = [f"{e.nev} ({e.metodus} {e.ut}): {'; '.join(e.hibak)}" for e in eredmenyek if not e.ok]
    assert not hibak, "A bemutató elakadna – futtasd: python foproba_futtat.py\n" + "\n".join(hibak)
    md = demo.jelentes(adat, eredmenyek, demo.elokeszites(ROOT, adat, api.app.version), "teszt", api.app.version, demo.commit(ROOT))
    assert demo.jelentes_lepesnevei(md) == [l.get("nev") for l in demo.lepesek(adat)]


# ---------------------------------------------------------------- főpróba
def test_foproba_jelentes(adat):
    f = ROOT / "docs" / "FOPROBA.md"
    assert f.exists(), "Nincs főpróba-jelentés – python foproba_futtat.py (lehetőleg --url-lel, az élő szerveren), majd commit."
    md = f.read_text(encoding="utf-8")
    assert md.startswith(demo.FEJLEC), "A docs/FOPROBA.md-t a foproba_futtat.py írja – kézzel ne szerkeszd."
    assert demo.jelentes_lepesnevei(md) == [l.get("nev") for l in demo.lepesek(adat)], \
        "A főpróba-jelentés elavult: a demo.yaml azóta változott – futtasd újra: python foproba_futtat.py"
    m = re.search(r"\*\*Verzió:\*\*\s*(\S+)", md)
    assert m and m[1] == api.app.version, \
        f"A főpróba a {m[1] if m else '?'} verzióval futott, az API most {api.app.version} – futtasd újra a főpróbát."
    assert "**Eredmény:** ✓" in md, "A főpróba nem sikerült (docs/FOPROBA.md, ✗ sorok) – javítsd, és futtasd újra."


# ---------------------------------------------------------------- védés
def test_vedesi_felkeszules(adat):
    f = ROOT / "docs" / "VEDES.md"
    assert f.exists(), "Hiányzik: docs/VEDES.md"
    t = f.read_text(encoding="utf-8")
    assert not re.search(r"\bP[EÉ]LDA\b|\bTODO\b|_{3,}", t), "A docs/VEDES.md még a példa vagy kitöltetlen (PÉLDA, TODO, ___)."
    hianyzik = [c for c in VEDES_FEJEZETEK if not fejezet(t, c).strip()]
    assert not hianyzik, f"Hiányzó vagy üres fejezetek (## …): {hianyzik}"

    utak = re.findall(r"^\|\s*`([^`]+)`\s*\|", fejezet(t, "Kódbejárás"), re.M)
    assert len(utak) >= MIN_FAJL, f"Kódbejárás: legalább {MIN_FAJL} fájl a táblázatban (| `src/app/…` | miért | ki |)."
    nincs = [u for u in utak if not (ROOT / u).is_file()]
    assert not nincs, f"Kódbejárás: ezek a fájlok nincsenek a repóban: {nincs}"

    kerdesek = re.split(r"^### ", fejezet(t, "Várható kérdések"), flags=re.M)[1:]
    jok = [k for k in kerdesek if re.search(r"\*\*Válasz:\*\*\s*\S", k) and re.search(r"\*\*Ki válaszol:\*\*\s*\S", k)]
    assert len(jok) >= MIN_KERDES, f"Várható kérdések: legalább {MIN_KERDES} kérdés **Válasz:** és **Ki válaszol:** sorral (most {len(jok)})."
    szerepek = {str(s) for s in adat.get("szerepek") or []}
    valaszolok = {m.strip() for k in jok for m in re.findall(r"\*\*Ki válaszol:\*\*\s*(.+)", k)}
    assert sum(any(s in v for v in valaszolok) for s in szerepek) >= 2, \
        "A kérdésekre a párból mindketten válaszoljatok (Ki válaszol: a demo.yaml szerepei közül)."


# ---------------------------------------------------------------- napló
def test_haladasi_naplo_30():
    md = (ROOT / "HALADAS.md").read_text(encoding="utf-8")
    resz = md.split("## 30. blokk", 1)[1].split("\n## ", 1)[0] if "## 30. blokk" in md else ""
    assert resz and "TODO" not in resz, "Töltsd ki a HALADAS.md 30. blokkos részét a bemutató után (minta: DEMODAY.md vége)."
    for mezo, mit in (("Bemutató", "melyik változat, mi ment jól, mi nem"), ("Védés", "milyen kérdést kaptatok, mit válaszoltatok"),
                      ("Visszajelzés", "mit mondott a bizottság és a közönség, mit javítotok a 31. blokkig")):
        assert re.search(rf"\*\*{mezo}:\*\*\s*\S", resz), f"**{mezo}:** {mit}"
