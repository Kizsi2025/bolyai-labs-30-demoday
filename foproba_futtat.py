"""A Demo Day főpróbája (30. blokk).

    python foproba_futtat.py                                # helyben: friss adatbázis, LLM_AL=1, kulcs nélkül
    python foproba_futtat.py --url http://127.0.0.1:8000    # az élő szerveren, ahogy a bemutatón fut (előbb indítsd el)
    python foproba_futtat.py --csak-ellenoriz               # csak az előkészületek, jelentés nélkül

Végigjátssza a demo.yaml lépéseit, ellenőrzi az előkészületeket (forgatókönyv, időterv, B-terv, git, címke),
és a docs/FOPROBA.md-be jelentést ír. A jelentést commitold: a bizottság ebből látja, mit próbáltatok ki.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from app import demo  # noqa: E402
from integracio_futtat import HttpKliens, helyi_kliens  # noqa: E402

JEL = {True: "✓", False: "✗", None: "–"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", help="egy futó szerver címe; ha nincs megadva, helyben fut (LLM_AL=1)")
    p.add_argument("--fajl", default=str(ROOT / "demo.yaml"))
    p.add_argument("--csak-ellenoriz", action="store_true", help="csak az előkészületek, jelentés nélkül")
    a = p.parse_args()
    adat = demo.betolt(a.fajl)
    from app import api
    ellenorzes = demo.elokeszites(ROOT, adat, api.app.version)

    print(f"Főpróba: {adat.get('projekt') or Path(a.fajl).name} · {'élő szerver: ' + a.url if a.url else 'helyben, LLM_AL=1'}\n")
    for nev, ok, megj in ellenorzes:
        print(f"{JEL[ok]} {nev}: {megj}")
    if a.csak_ellenoriz:
        sys.exit(1 if any(o is False for _, o, _ in ellenorzes) else 0)

    if a.url:
        kliens = HttpKliens(a.url)
        try:
            kliens.request("GET", "/health")
        except Exception as e:  # noqa: BLE001 – bármi is a hiba, a B-terv jön
            print(f"\n✗ A szerver nem érhető el ({a.url}): {type(e).__name__}")
            print("B-terv:\n" + "\n".join(f"  - {b}" for b in adat.get("b_terv") or []))
            sys.exit(1)
        mod = f"élő szerver ({a.url})"
    else:
        kliens, mod = helyi_kliens(), "helyben (LLM_AL=1, friss adatbázis)"

    print()
    eredmenyek = demo.lepesek_futtatasa(kliens, adat)
    for e, l in zip(eredmenyek, demo.lepesek(adat), strict=False):
        print(f"{JEL[e.ok]} {e.nev:<32} {l.get('ki', ''):<14} {e.metodus:<6} {e.ut:<30} {e.statusz} (várt {e.vart}) {e.ms:6.0f} ms")
        for h in e.hibak:
            print(f"    → {h}")
    md = demo.jelentes(adat, eredmenyek, ellenorzes, mod, api.app.version, demo.commit(ROOT))
    cel = ROOT / "docs" / "FOPROBA.md"
    cel.parent.mkdir(exist_ok=True)
    cel.write_text(md, encoding="utf-8")
    ok = "mehet a bemutató" in md
    print(f"\n{'Kész' if ok else 'Javítani kell'}: {cel.relative_to(ROOT)} – tervezett idő {demo.tervezett_mp(adat)} mp / {adat.get('idokeret_perc')} perc")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
