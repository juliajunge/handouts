# Handouts von Julia Junge

Neue oder geänderte Handouts immer mit dem Skill `handout-veroeffentlichen` (`.claude/skills/handout-veroeffentlichen/SKILL.md`) bauen und veröffentlichen. Gestaltung nach dem Skill `julia-junge-design` (Repo juliajunge/Claude_allgemein).

- Kurz: `handouts/<name>/handout.md` anlegen → `python build.py` → PDF prüfen → Push auf `main`.
- Die Handouts liegen auf https://www.juliajunge.de/handouts/ (JPBerlin), nicht mehr auf GitHub Pages. Links nie auf `juliajunge.github.io` setzen, das leitet nur noch weiter.
- Hochgeladen wird über das Repository `juliajunge/website_juliajunge` (stündlich oder per Action „Neue Handouts übernehmen“).
- Skripte nur als eigene Dateien, nie im HTML (Content-Security-Policy der Website).
- Sprache in Texten und Commits: Deutsch, du-Ansprache.
- Änderungen an `vorlage/` betreffen alle Handouts: danach alle PDFs neu bauen und Seitenzahlen vergleichen.
