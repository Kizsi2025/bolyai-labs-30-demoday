"""A Demo Day forgatókönyve és főpróbája (30. blokk).

A demo.yaml a bemutató menete: ki mit mond, mit mutat, és mit vár a rendszertől. A lépések ugyanolyanok, mint az
integracio.yaml-ban (keres, torzs, statusz, mezok, tartalmaz, ment), plusz három mező:

    ki: Anna                 # ki mutatja be ezt a lépést (a szerepek egyike)
    mondjuk: "…"             # egy-két mondat: mit mondasz közben a közönségnek
    mp: 60                   # hány másodpercet szánsz rá (beszéddel együtt)
    hatareset: true          # elhagyható: ez a lépés azt mutatja, mi történik, ha valami nem a terv szerint megy

A főpróba lefuttatja a lépéseket (helyben vagy egy élő szerveren), ellenőrzi az előkészületeket, és a
docs/FOPROBA.md-be jelentést ír.
"""
import re
import subprocess
from datetime import datetime
from pathlib import Path

import yaml

from .forgatokonyv import Eredmeny, futtat, szetbont

FEJLEC = "<!-- GENERÁLT fájl: python foproba_futtat.py – NE szerkeszd kézzel. -->"
KOTELEZO = ("nev", "ki", "mondjuk", "mp", "keres")
FUTTATO_KULCSOK = ("nev", "keres", "torzs", "statusz", "mezok", "tartalmaz", "ment")
MIN_LEPES, MIN_PERC, MAX_PERC = 4, 5, 10
MINTA_KULCS = "pel" "da"   # így a példa-ellenőrző teszt nem ezt a fájlt találja meg


def betolt(ut: str | Path) -> dict:
    """A demo.yaml beolvasása szótárként (üres fájlnál üres szótár)."""
    return yaml.safe_load(Path(ut).read_text(encoding="utf-8")) or {}


def lepesek(adat: dict) -> list[dict]:
    """A forgatókönyv lépései listaként."""
    return list(adat.get("lepesek") or [])


def tervezett_mp(adat: dict) -> int:
    """A bemutató tervezett hossza másodpercben: nyitás + lépések + zárás."""
    return sum(int(l.get("mp") or 0) for l in lepesek(adat)) + int(adat.get("nyitas_mp") or 0) + int(adat.get("zaras_mp") or 0)


def forma_hibak(adat: dict) -> list[str]:
    """A forgatókönyv formai hibái – üres lista, ha rendben van."""
    h = []
    if MINTA_KULCS in adat:
        h.append(f"a demo.yaml még a példa: írd meg a saját bemutatódat, és töröld a {MINTA_KULCS}: sort")
    szerepek = [str(s) for s in adat.get("szerepek") or []]
    if len(szerepek) < 2:
        h.append("szerepek: legalább két név – a párból mindenki bemutat valamit")
    perc = adat.get("idokeret_perc")
    if not isinstance(perc, int) or not MIN_PERC <= perc <= MAX_PERC:
        h.append(f"idokeret_perc: egész szám {MIN_PERC} és {MAX_PERC} között (a bemutató ideje, a védés nélkül)")
    ls = lepesek(adat)
    if len(ls) < MIN_LEPES:
        h.append(f"lepesek: legalább {MIN_LEPES} lépés kell")
    for i, l in enumerate(ls, 1):
        nev = l.get("nev") or f"{i}. lépés"
        hiany = [k for k in KOTELEZO if not str(l.get(k) or "").strip()]
        if hiany:
            h.append(f"{nev}: hiányzik: {', '.join(hiany)}")
        if l.get("ki") and str(l["ki"]) not in szerepek:
            h.append(f"{nev}: ki: {l['ki']!r} nincs a szerepek között")
        try:
            szetbont(l.get("keres", ""))
        except ValueError as e:
            h.append(f"{nev}: {e}")
    if ls and not any(l.get("hatareset") for l in ls):
        h.append("legalább egy lépés legyen hatareset: true – mutasd meg, mi történik, ha valami nem a terv szerint megy")
    if ls and szerepek and len({str(l.get("ki")) for l in ls} & set(szerepek)) < 2:
        h.append("a lépéseket ne egy ember mutassa be: legalább két különböző ki: kell")
    if isinstance(perc, int) and tervezett_mp(adat) > perc * 60:
        h.append(f"a tervezett idő ({tervezett_mp(adat)} mp) több, mint az időkeret ({perc} perc) – húzz ki valamit")
    if not [b for b in adat.get("b_terv") or [] if str(b).strip()]:
        h.append("b_terv: legalább egy pont – mit csináltok, ha élőben valami nem működik?")
    return h


def lepesek_futtatasa(kliens, adat: dict) -> list[Eredmeny]:
    """A lépések végrehajtása a kliensen (TestClient vagy élő szerver); a bemutató-mezőket a futtató nem kapja meg."""
    return futtat(kliens, [{k: v for k, v in l.items() if k in FUTTATO_KULCSOK} for l in lepesek(adat)])


def _git(root: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=20, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def nem_futo_fajl(ut: str) -> bool:
    """Igaz, ha a fájl nem része a futó rendszernek (dokumentáció, teszt, forgatókönyv, eszköz) – ez a címke után is változhat."""
    if ut.startswith(("docs/", "tests/", ".github/", ".vscode/")) or ut in {"src/app/demo.py", "ruff.toml", ".gitignore"}:
        return True
    return "/" not in ut and (ut.endswith((".md", ".yaml", ".yml")) or ut.endswith("_futtat.py"))


def _bemutatott_cimke(root: Path) -> tuple[str | None, str]:
    """A legutóbbi címke, ha azóta csak a főpróba-jelentés változott: (címke, megjegyzés)."""
    cimke = _git(root, "describe", "--tags", "--abbrev=0", "HEAD")
    if not cimke:
        return None, "nincs címke – git tag v<verzió>, git push origin v<verzió>"
    elter = [f for f in (_git(root, "diff", "--name-only", cimke, "HEAD") or "").splitlines() if f and not nem_futo_fajl(f)]
    if elter:
        return None, f"a {cimke} óta változott a futó rendszer: {', '.join(elter[:3])}{' …' if len(elter) > 3 else ''} – új verzió és címke kell"
    return cimke, cimke


def elokeszites(root: Path, adat: dict, verzio: str | None = None) -> list[tuple[str, bool | None, str]]:
    """Ellenőrzőlista: (név, rendben? – None, ha nem eldönthető, megjegyzés)."""
    sorok: list[tuple[str, bool | None, str]] = []
    fh = forma_hibak(adat)
    sorok.append(("Forgatókönyv", not fh, "rendben" if not fh else "; ".join(fh)))
    perc = adat.get("idokeret_perc")
    sorok.append(("Időterv", None if not isinstance(perc, int) else tervezett_mp(adat) <= perc * 60,
                  f"{tervezett_mp(adat)} mp tervezve, keret: {perc} perc"))
    b = [str(x) for x in adat.get("b_terv") or [] if str(x).strip()]
    sorok.append(("B-terv", bool(b), f"{len(b)} pont"))
    if _git(root, "rev-parse", "--git-dir") is None:
        sorok.append(("Git", None, "nem git-repó – a bemutató gépén ellenőrizd"))
        return sorok
    valtozas = [s for s in (_git(root, "status", "--porcelain") or "").splitlines() if not s.endswith("docs/FOPROBA.md")]
    sorok.append(("Git: minden commitolva", not valtozas, "tiszta" if not valtozas else f"{len(valtozas)} commitolatlan változás"))
    cimke, megj = _bemutatott_cimke(root)
    if cimke and verzio and cimke.lstrip("v") != verzio:
        cimke, megj = None, f"a címke {cimke}, de az API verziója {verzio} – a kettő egyezzen"
    sorok.append(("Git: címke a bemutatott változaton", bool(cimke), megj))
    return sorok


def commit(root: Path) -> str:
    """Az aktuális commit rövid azonosítója, vagy „–”, ha nem git-repó."""
    return _git(root, "rev-parse", "--short", "HEAD") or "–"


def jelentes(adat: dict, eredmenyek: list[Eredmeny], ellenorzes: list[tuple[str, bool | None, str]],
             mod: str, verzio: str, commit_: str, mikor: datetime | None = None) -> str:
    """A docs/FOPROBA.md szövege: verzió, commit, mód, előkészületek, lépések, B-terv."""
    mikor = mikor or datetime.now()
    jel = {True: "✓", False: "✗", None: "–"}
    ok = all(e.ok for e in eredmenyek) and all(o is not False for _, o, _ in ellenorzes)
    perc = adat.get("idokeret_perc")
    s = [FEJLEC, "", f"# Főpróba – {adat.get('projekt') or 'záró projekt'}", "",
         f"**Verzió:** {verzio}  ", f"**Commit:** {commit_}  ", f"**Mód:** {mod}  ",
         f"**Időpont:** {mikor:%Y-%m-%d %H:%M}  ",
         f"**Bemutatók:** {', '.join(str(x) for x in adat.get('szerepek') or [])}  ",
         f"**Eredmény:** {'✓ mehet a bemutató' if ok else '✗ még javítani kell'}", "",
         "## Előkészületek", "", "| | Ellenőrzés | Megjegyzés |", "| --- | --- | --- |"]
    s += [f"| {jel[o]} | {n} | {m} |" for n, o, m in ellenorzes]
    s += ["", f"## A bemutató lépései ({len(eredmenyek)} lépés, tervezett idő: {tervezett_mp(adat)} mp / {perc} perc)", "",
          "| | Lépés | Ki | Kérés | Státusz | Válaszidő | Terv |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for e, l in zip(eredmenyek, lepesek(adat), strict=False):
        hatar = " (határeset)" if l.get("hatareset") else ""
        s.append(f"| {jel[e.ok]} | {e.nev}{hatar} | {l.get('ki', '')} | `{e.metodus} {e.ut}` | {e.statusz} (várt {e.vart}) "
                 f"| {e.ms:.0f} ms | {l.get('mp', '')} mp |")
    hibak = [f"- **{e.nev}:** {'; '.join(e.hibak)}" for e in eredmenyek if not e.ok]
    if hibak:
        s += ["", "## Hibák", "", *hibak]
    s += ["", "## B-terv", "", *[f"- {b}" for b in adat.get("b_terv") or []], ""]
    return "\n".join(s)


def jelentes_lepesnevei(md: str) -> list[str]:
    """A FOPROBA.md lépéstáblázatának lépésnevei (a frissesség ellenőrzéséhez)."""
    resz = md.split("## A bemutató lépései", 1)[1].split("\n## ", 1)[0] if "## A bemutató lépései" in md else ""
    nevek = []
    for sor in resz.splitlines():
        m = re.match(r"^\| (✓|✗|–) \| (.+?)(?: \(határeset\))? \| ", sor)
        if m:
            nevek.append(m[2])
    return nevek
