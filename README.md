# Handouts von Julia Junge

Jedes Handout gibt es zweimal: als **Webseite** zum Lesen am Handy oder Laptop und als **druckoptimiertes PDF** (A4) zum Herunterladen.
Beides wird bei jeder Änderung automatisch neu gebaut und auf der Website bei JPBerlin veröffentlicht.

- Übersicht: https://www.juliajunge.de/handouts/
- Beispiel: https://www.juliajunge.de/handouts/ki-arbeitsprofile/
- PDF dazu: https://www.juliajunge.de/handouts/ki-arbeitsprofile/ki-arbeitsprofile-bauen.pdf

Die Adressen bleiben gleich, auch wenn sich der Inhalt ändert. Kurz-URLs musst du deshalb nur einmal einrichten.

## Ein Handout ändern

1. Auf github.com die Datei `handouts/<name>/handout.md` öffnen.
2. Auf den Stift (Bearbeiten) klicken, Text ändern.
3. **Commit changes** klicken.
4. Die Website übernimmt die Änderung automatisch, tagsüber innerhalb von etwa einer Stunde. Wenn es schneller gehen soll, siehe „Veröffentlichen“.

Datum unter `stand:` mit ändern, damit es im Fuß stimmt.

## Veröffentlichen

1. Bei jeder Änderung auf `main` baut die Action „Handouts bauen und veröffentlichen“ alle Seiten und PDFs und legt sie im [Release „website“](https://github.com/juliajunge/handouts/releases/tag/website) ab (1–2 Minuten).
2. Das Repository `website_juliajunge` schaut tagsüber jede Stunde nach und lädt Neues zu JPBerlin hoch.

**Sofort hochladen:** in `website_juliajunge` unter **Actions → Neue Handouts übernehmen → Run workflow** klicken.

**Alte Adressen:** `juliajunge.github.io/handouts/…` leitet auf die Website weiter (`weiterleitungen.py`). PDFs und Word-Dateien kann GitHub nicht weiterleiten, deshalb liegen sie dort in der aktuellen Fassung noch einmal.

## Ein neues Handout anlegen

1. Einen neuen Ordner unter `handouts/` anlegen, z. B. `handouts/prompting-grundlagen/`. Der Ordnername wird Teil der Adresse – kleine Buchstaben, Bindestriche, keine Umlaute.
   Unterordner gehen auch, z. B. `handouts/registrierung/claude/` → Adresse `…/handouts/registrierung/claude/`. Alle Handouts eines Unterordners stehen auf der Übersicht in einer gemeinsamen Karte (nur Links zur Webansicht, Beschriftung aus `kurztitel:`). Titel und Beschreibung der Karte kommen aus `gruppe.yml` im Ordner, z. B. `handouts/registrierung/gruppe.yml`.
2. Darin eine Datei `handout.md` anlegen (am einfachsten: eine bestehende kopieren).
3. Bilder in denselben Ordner hochladen.

## Aufbau einer `handout.md`

Oben steht der Kopfbereich zwischen zwei `---`-Zeilen:

```yaml
---
titel: KI-Arbeitsprofile bauen
label: Handout                 # kleines Etikett über dem Titel (optional)
stand: 28. September 2026
bild: drache-laptop.png        # Bild rechts neben dem Titel (optional), auch Vorschaubild beim Teilen
bild_alt: Drache springt aus einem Laptop
pdf_name: ki-arbeitsprofile-bauen   # Dateiname des PDFs (optional)
kurzlink: kurz.link/profile    # erscheint im Druck in der Fußzeile (optional)
format: quer                   # ganzes Handout im Querformat drucken (optional)
quelle: 2025, adaptiert nach …  # ersetzt „Autorin … Stand …“ im Fuß (optional)
newsletter: nein               # keine Newsletter-Anmeldung unter der Webseite (optional)
word: ja                       # zusätzlich Word-Download zum Weiterbearbeiten (optional)
lizenz: cc0                    # CC0-Text: kein CC-BY-SA-Logo im Fuß (optional)
stil: leitlinien               # eigene CSS-Klasse am body (optional)
---
```

Danach folgt der Text in Markdown:

| Schreibweise | Ergebnis |
| --- | --- |
| `## Überschrift` | grüne Kapitelüberschrift |
| `**fett**`, `*kursiv*` | fett, kursiv |
| `==Text==` | gelbe Marker-Hervorhebung |
| `[Linktext](https://…)` | Link – im Druck wird die Adresse dahinter ausgeschrieben |
| `![Beschreibung](bild.png)` | Bild aus dem Handout-Ordner |

### Bausteine

**Karten** (Raster aus Kästen) – außen vier Doppelpunkte, innen drei:

```markdown
:::: karten

::: karte Assistenzen
Text der Karte …

> Kleingedruckter Hinweis am Ende der Karte
:::

::: rahmenkarte Agenten
Karte nur mit Rahmen statt Hintergrundfarbe
:::

::::
```

Ohne Titel hinter `karte` bzw. `rahmenkarte` bekommt die Karte kein Etikett.

**Nummerierte Schritte** (orange Kreise):

```markdown
::: schritte
1. ### Erster Schritt
   Erklärung …

2. ### Zweiter Schritt
   Erklärung …
:::
```

Im Druck stehen die Schritte zweispaltig. Mit `::: schritte untereinander` stehen sie in einer Spalte.

**Tipp-Kasten** (grüner Rahmen mit Sternchen):

```markdown
::: tipp
**Tipp:** Text …
:::
```

**Auswahl** (orange gerahmt, zum Entscheiden zwischen Varianten) – außen vier Doppelpunkte, innen drei:

```markdown
:::: wahl Entscheide dich für eine Variante
Erklärung …

::: variante Variante A · Restriktiv
Text …
:::

::: variante Variante B · Offen
Text …
:::
::::
```

**Nur Webansicht / nur PDF:** `::: weiterlesen` (leise Linksammlung, nur im Web, Anker `#weiterlesen`) und `::: nurdruck` (nur im PDF, z. B. ein Verweis auf die Webansicht). Beides fehlt in der Word-Datei.

**Ganzseitiges Bild im Querformat** (kommt im PDF auf eine eigene Seite hinter die Fußzeile):

```markdown
::: canvas
## Canvas: So planst du deine Assistenz

![Beschreibung](canvas.png)
:::
```

## Technik

- `vorlage/` – Layout (`handout.css`), Seitengerüst, Schriften (Baloo 2, Open Sans – lokal eingebunden, keine Google-Verbindung) und Logo
- `build.py` – baut alles nach `site/`
- `weiterleitungen.py` – baut die Weiterleitungen für die alten GitHub-Adressen nach `pages/`
- `.github/workflows/veroeffentlichen.yml` – baut bei jeder Änderung auf `main` und stellt das Ergebnis für die Website bereit
- Die Website erlaubt nur Skripte aus eigenen Dateien. Skripte deshalb als `.js`-Datei nach `vorlage/` legen, nie direkt ins HTML schreiben, auch kein `onclick="…"`. Fremde Bilder und Schriften sind ebenfalls gesperrt.

Lokal testen:

```bash
pip install -r requirements.txt
python -m playwright install chromium
python build.py            # Webseiten + PDFs
python build.py --ohne-pdf # nur Webseiten
```

## Bereiche auf der Übersicht

Die Übersicht ist in vier farbige Bereiche geteilt: **KI verstehen** (gelb), **KI einrichten** (hellgrün), **Für Fortgeschrittene** (orange) und **Für Organisationen** (dunkelgrün). Welche Karte in welchem Bereich und an welcher Stelle steht, legt `bereiche.yml` fest:

```yaml
- id: starten                 # Sprungmarke: …/handouts/#starten
  titel: Starten mit KI
  beschreibung: Ein Satz unter der Überschrift.
  farbe: hellgruen            # gelb, hellgruen, orange oder dunkelgruen
  inhalte:
    - handout: registrierung              # Ordnername unter handouts/ (auch Gruppen)
      kurz: Schritt für Schritt …         # Kartentext, höchstens 3 Zeilen (ca. 100 Zeichen)
    - werkzeug: KI-Standortbestimmung     # Titel aus werkzeuge.yml
    - extern: Reseller-Liste              # Karte mit Link auf eine andere Seite, ohne PDF
      link: https://www.juliajunge.de/handouts/ki-reseller-vergleich/
      knopf: Zur Liste                    # optional, sonst „Zur Seite“
      etikett: Blog und Webinar           # optional, kleines Etikett über dem Titel
    - kurs: "Modul 1 – Grundlagen"        # breite Werbekarte mit Bild aus vorlage/bilder/ (siehe bereiche.yml)
    - demnaechst: Bilder generieren       # Karte „In Arbeit“ ohne Link
      beschreibung: Ein Satz dazu.
```

Ohne `kurz:` steht auf der Karte die `beschreibung` aus dem Handout – längere Texte werden nach drei Zeilen abgeschnitten. Externe Links öffnen sich in einem neuen Tab. Ein neues Handout musst du dort mit `- handout: <ordner>` eintragen. Fehlt es, steht es unten unter „Weitere Handouts“ und der Build gibt einen Hinweis aus. Ist ein Handout fertig, das bisher als `demnaechst:` angekündigt war, ersetzt du die Zeile durch `handout:`.

## Sammelseiten (nicht verlinkt)

Kleine Übersichten mit ausgewählten Handouts, z. B. zum Verlinken im Workshop, stehen in `sammelseiten.yml`. Von der Hauptübersicht aus sind sie nicht verlinkt – nur wer die Adresse kennt, kommt hin. Aufbau wie `bereiche.yml`, plus `pfad` (Adresse), `titel`, `label`, `einleitung` und optional `bild` und `beschreibung` (ein Satz für die Vorschau beim Teilen). Suchmaschinen nehmen Sammelseiten nicht auf. Einzelne Handouts aus einer Gruppe trägst du mit `- handout: registrierung/claude` ein.

- Registrierung + KI-Training abschalten: https://www.juliajunge.de/handouts/registrierung/

## Online-Werkzeuge auf der Übersicht

Interaktive Seiten wie die [KI-Standortbestimmung](https://www.juliajunge.de/handouts/ki-standortbestimmung/) stehen in `werkzeuge.yml` (`titel`, `beschreibung`, `link`, `knopf` und optional `hinweis`) und werden in `bereiche.yml` mit `- werkzeug: <titel>` einem Bereich zugeordnet. Dort haben sie einen Rahmen statt einer Fläche und keinen PDF-Knopf. Ein Werkzeug ohne Bereich erscheint unten unter „Außerdem: zum Online-Ausfüllen“.

## Interaktive Seiten im Repo

Interaktive Seiten, die du hier im Repo pflegen willst, liegen als eigenes kleines Projekt unter `interaktiv/<name>/` (HTML, CSS, JavaScript). `build.py` kopiert sie unverändert nach `…/handouts/<name>/`; Schriften, Farben, Kopf und Fuß kommen aus `vorlage/handout.css`. Auf die Übersicht kommen sie wie Online-Werkzeuge über `werkzeuge.yml` und `bereiche.yml`.

- [KI-Standortbestimmung](https://www.juliajunge.de/handouts/ki-standortbestimmung/) – `interaktiv/ki-standortbestimmung/`, alle Texte in `inhalt.js`
- [Wie KI ihre Antworten würfelt](https://www.juliajunge.de/handouts/ki-wuerfelt/) – `interaktiv/ki-wuerfelt/`
