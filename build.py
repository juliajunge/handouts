"""Baut alle Handouts als Webseite und druckoptimiertes PDF nach site/.

Aufruf:  python build.py            (Webseiten + PDFs)
         python build.py --ohne-pdf (nur Webseiten, schneller zum Testen)
"""

import hashlib
import html as html_modul
import os
import re
import shutil
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup
from markdown_it import MarkdownIt
from mdit_py_plugins.container import container_plugin
from PIL import Image

from word import schreibe_word

ROOT = Path(__file__).parent
HANDOUTS = ROOT / "handouts"
VORLAGE = ROOT / "vorlage"
SITE = ROOT / "site"
INTERAKTIV = ROOT / "interaktiv"
# Dort liegen die Handouts nach dem Hochladen
ADRESSE = "https://www.juliajunge.de/handouts/"


def container(md, name, oeffnen, schliessen="</div>\n"):
    """Registriert einen ::: name ... ::: Block. oeffnen(info) liefert das öffnende HTML."""

    def render(self, tokens, idx, _options, _env):
        token = tokens[idx]
        if token.nesting == 1:
            info = token.info.strip()[len(name):].strip()
            return oeffnen(md.utils.escapeHtml(info))
        return schliessen

    md.use(container_plugin, name, render=render)


def karten_label(titel):
    """Etikett über der Karte; ohne Titel (nur ::: karte) gibt es keins."""
    return f'<div class="karte-label">{titel}</div>\n' if titel else ""


def markdown():
    md = MarkdownIt("commonmark", {"typographer": False})
    container(md, "karten", lambda _: '<div class="karten">\n')
    container(md, "karte", lambda t: f'<div class="karte">\n{karten_label(t)}')
    container(md, "rahmenkarte", lambda t: f'<div class="karte karte--rahmen">\n{karten_label(t)}')
    container(md, "schritte", lambda t: '<div class="schritte schritte--untereinander">\n' if t == "untereinander" else '<div class="schritte">\n')
    container(
        md, "tipp",
        lambda _: '<aside class="tipp" role="note"><img class="tipp-icon" src="../vorlage/bilder/icon-tipp.svg" alt="">\n<div class="tipp-text">\n',
        "</div></aside>\n",
    )
    container(md, "canvas", lambda _: '<section class="canvas">\n', "</section>\n")
    # Auswahl: Leser*innen entscheiden sich für genau eine Variante (z. B. bei Leitlinien)
    container(
        md, "wahl",
        lambda t: f'<div class="wahl">\n<div class="wahl-kopf"><span class="wahl-label">Entscheide dich</span><span class="wahl-titel">{t}</span></div>\n<div class="wahl-inhalt">\n',
        "</div>\n</div>\n",
    )
    container(
        md, "variante",
        lambda t: f'<div class="variante"><i class="ankreuzen"></i>\n<div class="variante-text">\n<div class="variante-label">{t}</div>\n',
        "</div>\n</div>\n",
    )
    # Hervorgehobene Ergänzung (z. B. "Neu in Version 5") mitten in einem Listeneintrag
    container(md, "ergaenzung", lambda t: f'<div class="ergaenzung">\n<div class="ergaenzung-label">{t}</div>\n')
    # nur Webansicht (z. B. Linksammlung) bzw. nur PDF (z. B. Verweis auf die Webansicht)
    container(md, "weiterlesen", lambda _: '<section class="weiterlesen nur-web" id="weiterlesen">\n', "</section>\n")
    container(md, "nurdruck", lambda _: '<div class="nur-druck">\n')
    return md


def ohne_protokoll(url):
    return re.sub(r"^(https?://)?(www\.)?", "", url).rstrip("/")


def link_markieren(m):
    """Links, deren Text schon die Adresse ist, bekommen im Druck keine zweite Adresse dahinter."""
    href, text = m.group(1), m.group(2)
    if ohne_protokoll(href) == ohne_protokoll(text):
        return f'<a class="url-sichtbar" href="{href}">{text}</a>'
    return m.group(0)


def lies_handout(ordner):
    text = (ordner / "handout.md").read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        sys.exit(f"{ordner}/handout.md: Kopfbereich zwischen --- fehlt")
    daten = yaml.safe_load(m.group(1)) or {}
    for pflicht in ("titel", "stand"):
        if not daten.get(pflicht):
            sys.exit(f"{ordner}/handout.md: Angabe '{pflicht}' fehlt im Kopfbereich")
    daten = {k: str(v) if v is not None else "" for k, v in daten.items()}
    daten.setdefault("label", "Handout")
    daten.setdefault("bild", "")
    daten.setdefault("bild_alt", "")
    daten.setdefault("kurzlink", "")
    daten.setdefault("beschreibung", "")
    daten.setdefault("format", "")
    daten.setdefault("quelle", "")
    daten.setdefault("lizenz", "")
    daten.setdefault("stil", "")
    daten.setdefault("word", "")
    daten.setdefault("kurztitel", daten["titel"])
    # Newsletter-Anmeldung unten auf der Webseite, abschaltbar mit "newsletter: nein"
    daten["newsletter"] = daten.get("newsletter", "ja").lower() not in ("nein", "false", "no", "aus")
    daten["slug"] = ordner.relative_to(HANDOUTS).as_posix()
    daten["pdf_datei"] = (daten.get("pdf_name") or ordner.name) + ".pdf"
    # Word-Download zum Weiterbearbeiten, einschaltbar mit "word: ja"
    ist_word = daten["word"].lower() in ("ja", "true", "yes", "an")
    daten["word_datei"] = (daten.get("pdf_name") or ordner.name) + ".docx" if ist_word else ""
    return daten, m.group(2)


def teilen_bild(ordner, bild, alt=""):
    """Vorschaubild beim Teilen (LinkedIn, WhatsApp …): kleines JPEG teilen.jpg neben der Seite, weil
    große PNGs dort oft nicht angezeigt werden. Ohne Bild gibt es keine Vorschau."""
    if not bild:
        return None
    with Image.open(bild) as original:
        rgba = original.convert("RGBA")
    rgba.thumbnail((1200, 1200))
    flaeche = Image.new("RGB", rgba.size, "white")
    flaeche.paste(rgba, mask=rgba.getchannel("A"))
    flaeche.save(ordner / "teilen.jpg", quality=82, optimize=True)
    return {"pfad": (ordner / "teilen.jpg").relative_to(SITE).as_posix(),
            "breite": rgba.width, "hoehe": rgba.height, "alt": alt}


def erstes_bild(html):
    """Dateiname und Alt-Text des ersten eigenen Bildes im Handout (ohne Symbole aus vorlage/)."""
    for tag in re.findall(r"<img[^>]*>", html):
        src = re.search(r'src="([^":]+)"', tag)
        if src and "vorlage/" not in src.group(1) and not src.group(1).endswith(".svg"):
            alt = re.search(r'alt="([^"]*)"', tag)
            return html_modul.unescape(src.group(1)), html_modul.unescape(alt.group(1)) if alt else ""
    return "", ""


def baue_seiten():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copytree(VORLAGE, SITE / "vorlage", ignore=shutil.ignore_patterns("*.j2"))
    kopiere_interaktiv()

    env = Environment(loader=FileSystemLoader(VORLAGE), autoescape=True)
    env.globals["adresse"] = ADRESSE
    # Prüfsumme hängt an der Adresse von CSS und Skripten, damit Browser nach Änderungen nicht die alte Datei aus dem Zwischenspeicher nehmen
    env.globals["version"] = lambda datei: hashlib.sha1((VORLAGE / datei).read_bytes()).hexdigest()[:8]
    seite = env.get_template("handout.html.j2")
    md = markdown()
    alle = []

    # Handouts dürfen in Unterordnern liegen, z. B. handouts/registrierung/claude/
    for ordner in sorted(p.parent for p in HANDOUTS.rglob("handout.md")):
        daten, text = lies_handout(ordner)
        # Weg zurück zur Übersicht und zu vorlage/: "../" je Ordnerebene
        daten["wurzel"] = "../" * len(Path(daten["slug"]).parts)
        html = md.render(text)
        html = html.replace('src="../vorlage/', f'src="{daten["wurzel"]}vorlage/')
        # ==Text== wird zur Marker-Hervorhebung
        html = re.sub(r"==(.+?)==", r"<mark>\1</mark>", html)
        html = re.sub(r'<a href="([^"]+)">([^<]+)</a>', link_markieren, html)
        # Querformat-Anhänge (::: canvas) kommen hinter die Fußzeile der ersten Seiten
        anhang = "".join(re.findall(r'<section class="canvas">.*?</section>\n', html, re.S))
        html = re.sub(r'<section class="canvas">.*?</section>\n', "", html, flags=re.S)

        ziel = SITE / daten["slug"]
        shutil.copytree(ordner, ziel, ignore=shutil.ignore_patterns("*.md"))
        bild, bild_alt = (daten["bild"], daten["bild_alt"]) if daten["bild"] else erstes_bild(html)
        teilen = teilen_bild(ziel, ziel / bild if bild else None, bild_alt)
        (ziel / "index.html").write_text(
            seite.render(**daten, teilen=teilen, inhalt=Markup(html), anhang=Markup(anhang)), encoding="utf-8"
        )
        if daten["word_datei"]:
            schreibe_word(md.parse(text), daten, ziel / daten["word_datei"])
            print(f"Word:  {ziel / daten['word_datei']}")
        alle.append(daten)
        print(f"Seite: {ziel / 'index.html'}")

    werkzeuge_datei = ROOT / "werkzeuge.yml"
    # Handouts in Unterordnern (z. B. registrierung/claude) teilen sich auf der Übersicht eine Karte.
    # Titel und Beschreibung der Karte stehen in gruppe.yml im übergeordneten Ordner.
    eintraege, gruppen = [], {}
    for h in alle:
        if "/" not in h["slug"]:
            eintraege.append(h)
            continue
        name = h["slug"].rsplit("/", 1)[0]
        if name not in gruppen:
            gruppe_datei = HANDOUTS / name / "gruppe.yml"
            gruppe = yaml.safe_load(gruppe_datei.read_text(encoding="utf-8")) if gruppe_datei.exists() else {}
            gruppen[name] = {"titel": name, "beschreibung": "", **(gruppe or {}), "slug": name, "handouts": []}
            eintraege.append(gruppen[name])
        gruppen[name]["handouts"].append(h)
    werkzeuge = (yaml.safe_load(werkzeuge_datei.read_text(encoding="utf-8")) if werkzeuge_datei.exists() else None) or []
    uebersicht = env.get_template("index.html.j2")
    bereiche_datei = ROOT / "bereiche.yml"
    bereiche = (yaml.safe_load(bereiche_datei.read_text(encoding="utf-8")) if bereiche_datei.exists() else None) or []
    bereiche, rest_handouts, rest_werkzeuge = ordne_bereiche(bereiche, eintraege, alle, werkzeuge, "bereiche.yml")
    for h in rest_handouts:
        print(f"Hinweis: '{h['titel']}' steht in keinem Bereich in bereiche.yml und erscheint unter „Weitere Handouts“")
    (SITE / "index.html").write_text(
        uebersicht.render(titel="Handouts", label="Material", basis="", pfad="", sprungmarken=True,
                          bereiche=bereiche, handouts=rest_handouts, werkzeuge=rest_werkzeuge),
        encoding="utf-8",
    )
    baue_sammelseiten(uebersicht, eintraege, alle, werkzeuge)
    (SITE / ".nojekyll").write_text("")
    return alle


def kopiere_interaktiv():
    """Interaktive Seiten (interaktiv/<name>/) sind eigene kleine Projekte aus HTML, CSS und JavaScript.
    Sie werden unverändert nach site/<name>/ kopiert, nutzen aber Schriften und Farben aus vorlage/."""
    if not INTERAKTIV.exists():
        return
    for ordner in sorted(p for p in INTERAKTIV.iterdir() if p.is_dir()):
        if (HANDOUTS / ordner.name).exists():
            sys.exit(f"interaktiv/{ordner.name}: Unter handouts/ gibt es schon einen Ordner mit diesem Namen")
        if not (ordner / "index.html").exists():
            sys.exit(f"interaktiv/{ordner.name}: index.html fehlt")
        shutil.copytree(ordner, SITE / ordner.name, ignore=shutil.ignore_patterns("*.md"))
        print(f"Interaktiv: {SITE / ordner.name / 'index.html'}")


def baue_sammelseiten(vorlage, eintraege, alle, werkzeuge):
    """Baut die Sammelseiten aus sammelseiten.yml – kleine Übersichten mit ausgewählten Handouts
    (z. B. zum Verlinken im Workshop). Sie sind von der Hauptübersicht aus nicht verlinkt."""
    datei = ROOT / "sammelseiten.yml"
    seiten = (yaml.safe_load(datei.read_text(encoding="utf-8")) if datei.exists() else None) or []
    for s in seiten:
        for pflicht in ("pfad", "titel", "bereiche"):
            if not s.get(pflicht):
                sys.exit(f"sammelseiten.yml: Angabe '{pflicht}' fehlt bei '{s.get('titel', s.get('pfad'))}'")
        pfad = s["pfad"].strip("/")
        ziel = SITE / pfad
        if (ziel / "index.html").exists():
            sys.exit(f"sammelseiten.yml: unter '{pfad}/' liegt schon ein Handout")
        ziel.mkdir(parents=True, exist_ok=True)
        bereiche, _, _ = ordne_bereiche(s["bereiche"], eintraege, alle, werkzeuge, "sammelseiten.yml")
        basis = "../" * len(Path(pfad).parts)
        bild = ""
        if s.get("bild"):
            # Bild liegt in einem Handout-Ordner (z. B. registrierung/claude/dragon-willkommen.png)
            bild = s["bild"]
            if not (SITE / bild).exists():
                sys.exit(f"sammelseiten.yml: Bild '{bild}' gibt es nicht unter handouts/")
        (ziel / "index.html").write_text(
            vorlage.render(titel=s["titel"], label=s.get("label", "Material"), einleitung=s.get("einleitung", ""),
                           beschreibung=s.get("beschreibung", ""), teilen=teilen_bild(ziel, SITE / bild if bild else None, s.get("bild_alt", "")),
                           bild=bild, bild_alt=s.get("bild_alt", ""), basis=basis, pfad=f"{pfad}/", sprungmarken=False,
                           bereiche=bereiche, handouts=[], werkzeuge=[]),
            encoding="utf-8",
        )
        print(f"Sammelseite: {ziel / 'index.html'}")


def ordne_bereiche(bereiche, eintraege, alle, werkzeuge, dateiname):
    """Verteilt Handouts, Gruppen und Werkzeuge auf die Bereiche (aus bereiche.yml oder sammelseiten.yml).
    Was dort nicht genannt ist, bleibt übrig und erscheint unten auf der Übersicht."""
    # einzelne Handouts aus Gruppen sind auch direkt ansprechbar, z. B. registrierung/claude
    nach_slug = {**{h["slug"]: h for h in alle}, **{h["slug"]: h for h in eintraege}}
    nach_titel = {w["titel"]: w for w in werkzeuge}
    vergeben = set()
    for b in bereiche:
        b["karten"] = []
        for eintrag in b.get("inhalte") or []:
            if "handout" in eintrag:
                ziel = nach_slug.get(eintrag["handout"])
                if ziel is None:
                    sys.exit(f"{dateiname}: Handout '{eintrag['handout']}' gibt es nicht unter handouts/")
                karte = {"art": "gruppe" if "handouts" in ziel else "handout", **ziel}
                if eintrag.get("kurz"):
                    karte["beschreibung"] = eintrag["kurz"]
                if eintrag.get("titel"):
                    karte["titel"] = eintrag["titel"]
                vergeben.add(("handout", eintrag["handout"]))
            elif "werkzeug" in eintrag:
                ziel = nach_titel.get(eintrag["werkzeug"])
                if ziel is None:
                    sys.exit(f"{dateiname}: Werkzeug '{eintrag['werkzeug']}' steht nicht in werkzeuge.yml")
                karte = {"art": "werkzeug", **ziel}
                if eintrag.get("kurz"):
                    karte["beschreibung"], karte["hinweis"] = eintrag["kurz"], ""
                vergeben.add(("werkzeug", eintrag["werkzeug"]))
            elif "extern" in eintrag:
                if not eintrag.get("link"):
                    sys.exit(f"{dateiname}: '{eintrag['extern']}' braucht eine Angabe 'link'")
                karte = {"art": "extern", "titel": eintrag["extern"], "link": eintrag["link"],
                         "knopf": eintrag.get("knopf", "Zur Seite"), "etikett": eintrag.get("etikett", ""), "beschreibung": eintrag.get("beschreibung", "")}
            elif "kurs" in eintrag:
                karte = {"etikett": "", "bild": "", "bild_alt": "", "knopf": "Zum Kurs", "beschreibung": "",
                         "hinweis": "", "mehr_link": "", "mehr_knopf": "Mehr erfahren", **eintrag,
                         "art": "kurs", "titel": eintrag["kurs"]}
            elif "demnaechst" in eintrag:
                karte = {"art": "demnaechst", "titel": eintrag["demnaechst"], "beschreibung": eintrag.get("beschreibung", "")}
            else:
                sys.exit(f"{dateiname}: unbekannter Eintrag {eintrag} im Bereich '{b.get('titel')}'")
            b["karten"].append(karte)
    rest_handouts = [h for h in eintraege if ("handout", h["slug"]) not in vergeben]
    rest_werkzeuge = [w for w in werkzeuge if ("werkzeug", w["titel"]) not in vergeben]
    return bereiche, rest_handouts, rest_werkzeuge


def baue_pdfs(alle):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        # Ohne diese Option rundet Chrome unter Linux Buchstabenbreiten auf ganze Pixel:
        # im PDF entstehen dann ungleichmäßige Abstände zwischen den Buchstaben.
        optionen = {"args": ["--font-render-hinting=none"]}
        if os.environ.get("CHROMIUM_PATH"):
            optionen["executable_path"] = os.environ["CHROMIUM_PATH"]
        browser = p.chromium.launch(**optionen)
        for daten in alle:
            ordner = SITE / daten["slug"]
            page = browser.new_page()
            page.goto((ordner / "index.html").resolve().as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.emulate_media(media="print")
            ziel = ordner / daten["pdf_datei"]
            page.pdf(path=str(ziel), prefer_css_page_size=True, print_background=True)
            page.close()
            print(f"PDF:   {ziel}")
        browser.close()


if __name__ == "__main__":
    handouts = baue_seiten()
    if "--ohne-pdf" not in sys.argv:
        baue_pdfs(handouts)
