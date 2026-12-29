"""Back-up van alles wat buiten Git leeft, met controlesommen. Alleen Python nodig.

python tools/genesis/veilig.py maak DOELMAP          kopieert en controleert elk bestand (sha256)
python tools/genesis/veilig.py controleer DOELMAP    leest de back-up terug en vergelijkt met de lijst
python tools/genesis/veilig.py verschil DOELMAP      wat is er sindsdien lokaal nieuw, gewijzigd of weg

Een bestaand bestand met andere inhoud in DOELMAP wordt niet overschreven: kies dan een nieuwe map.
"""
import hashlib, json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[2]; WEG = ("__pycache__", ".git", ".venv"); WEGWERP = ("cache/herbouw/", "cache/toets/", "cache/ref6b/"); LIJST = "controlesommen.json"


def som(p):
    with open(p, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()


def bestanden():
    """Genegeerde, niet-gevolgde en gewijzigde bestanden: precies dat wat een kopie van GitHub mist."""
    git = lambda *a: [x for x in subprocess.run(["git", "-C", str(R), *a, "-z"], capture_output=True, text=True, encoding="utf8", check=True).stdout.split("\0") if x]
    return sorted({f for f in git("ls-files", "--others") + git("diff", "--name-only", "HEAD") if (R / f).is_file() and not f.startswith(WEGWERP) and not any(d in Path(f).parts for d in WEG)})


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("maak", "controleer", "verschil"): raise SystemExit(__doc__)
    wat, B = sys.argv[1], Path(sys.argv[2]).expanduser().resolve(); lijst = B / LIJST
    if B == R or R in B.parents: raise SystemExit("FOUT: kies een map buiten de repository")
    oud = json.loads(lijst.read_text(encoding="utf8")) if lijst.exists() else {}
    if wat == "maak":
        F = bestanden(); groot = sum((R / f).stat().st_size for f in F); B.mkdir(parents=True, exist_ok=True); vrij = shutil.disk_usage(B).free
        if vrij < groot + 20e9: raise SystemExit(f"FOUT: {groot / 1e9:.1f} GB nodig plus 20 GB reserve, {vrij / 1e9:.1f} GB vrij")
        def een(f):
            a, d = som(R / f), B / f
            if d.exists() and som(d) != a: raise SystemExit(f"FOUT: {f} staat er al met andere inhoud")
            if not d.exists(): d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(R / f, d)
            if som(d) != a: raise SystemExit(f"FOUT: kopie wijkt af: {f}")
            return f, a
        with ThreadPoolExecutor(4) as t: L = dict(t.map(een, F))
        lijst.write_text(json.dumps({**oud, **L}, indent=1), encoding="utf8"); print("BACK-UP", len(L), "bestanden,", round(groot / 1e9, 2), "GB, alle sommen gelijk")
    elif not oud: raise SystemExit("FOUT: geen controlesommen.json in die map")
    elif wat == "controleer":
        with ThreadPoolExecutor(4) as t: fout = [f for f, ok in zip(oud, t.map(lambda f: (B / f).is_file() and som(B / f) == oud[f], oud)) if not ok]
        print("CONTROLE", len(oud), "bestanden,", len(fout), "fout", fout[:10]); sys.exit(bool(fout))
    else:
        nu = set(bestanden()); nieuw = sorted(nu - set(oud)); weg = sorted(f for f in oud if not (R / f).exists()); anders = [f for f in sorted(nu & set(oud)) if som(R / f) != oud[f]]
        for n, l in (("NIEUW", nieuw), ("GEWIJZIGD", anders), ("LOKAAL WEG", weg)): print(n, len(l), *l[:15], sep="\n  " if l else " ")


if __name__ == "__main__": main()
