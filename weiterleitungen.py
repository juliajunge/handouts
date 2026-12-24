"""Baut nach pages/, was auf den alten GitHub-Adressen (juliajunge.github.io/handouts/) liegt.

Die Handouts liegen auf https://www.juliajunge.de/handouts/. Verschickte und gedruckte alte Adressen
sollen aber weiter funktionieren: Jede Seite aus site/ wird hier zu einer kleinen Weiterleitungsseite.
PDF- und Word-Dateien kann GitHub Pages nicht weiterleiten, sie liegen dort deshalb in der aktuellen
Fassung noch einmal.

Aufruf (nach build.py):  python weiterleitungen.py
"""

import shutil

from build import ADRESSE, ROOT, SITE

PAGES = ROOT / "pages"

# replace() statt neuem Verlaufseintrag, damit der Zurück-Knopf funktioniert. Sprungmarken (#…) bleiben erhalten.
SEITE = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Umgezogen auf juliajunge.de</title>
<link rel="canonical" href="{ziel}">
<script>location.replace({skript});</script>
<noscript><meta http-equiv="refresh" content="0; url={ziel}"></noscript>
</head>
<body>
<p>Diese Seite ist umgezogen: <a href="{ziel}">{ziel}</a></p>
</body>
</html>
"""


def baue_weiterleitungen():
    if PAGES.exists():
        shutil.rmtree(PAGES)
    PAGES.mkdir()
    for datei in sorted(SITE.rglob("*")):
        relativ = datei.relative_to(SITE)
        if datei.name == "index.html":
            pfad = "" if relativ.parent.name == "" else f"{relativ.parent.as_posix()}/"
            ziel = ADRESSE + pfad
            inhalt = SEITE.format(ziel=ziel, skript=f'"{ziel}" + location.search + location.hash')
        elif datei.suffix in (".pdf", ".docx"):
            inhalt = None
        else:
            continue
        neu = PAGES / relativ
        neu.parent.mkdir(parents=True, exist_ok=True)
        if inhalt is None:
            shutil.copy2(datei, neu)
        else:
            neu.write_text(inhalt, encoding="utf-8")
    # Unbekannte Adressen: gleicher Pfad auf der Website, die kennt die passende Fehlerseite
    pfad = 'location.pathname.replace(/^\\/handouts\\//, "")'
    (PAGES / "404.html").write_text(
        SEITE.format(ziel=ADRESSE, skript=f'"{ADRESSE}" + {pfad} + location.search + location.hash'), encoding="utf-8"
    )
    (PAGES / ".nojekyll").write_text("")
    print(f"Weiterleitungen: {len(list(PAGES.rglob('*.html')))} Seiten in {PAGES}")


if __name__ == "__main__":
    baue_weiterleitungen()
