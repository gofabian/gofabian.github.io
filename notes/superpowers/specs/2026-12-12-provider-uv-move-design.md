# Provider nach `provider/` verschieben und auf uv migrieren

## Absicht und Umfang

Aufgabe 1 des Grobplans umsetzen: Den bestehenden Provider in `provider/` als eigenständiges uv-Projekt organisieren und Poetry ablösen, ohne seine erzeugten Ausgaben oder die Root-Verzeichnisse `data/`, `docs/` und `notes/` zu verschieben. Der Provider wird regulär mit `provider/` als Arbeitsverzeichnis gestartet.

Verschoben werden Provider-Python-Dateien, `README.md`, Templates, `ibgateway.sh`, `constituents.csv` und die Projektkonfiguration. Das Poetry-Lockfile im Root wird durch `provider/uv.lock` ersetzt. Der GitHub-Workflow bleibt im Root-Verzeichnis des Repositories.

## Ziele und Nicht-Ziele

- Provider lokal und in CI aus `provider/` startbar machen.
- Provider-Abhängigkeiten und Lockfile in `provider/` isolieren und mit uv verwalten.
- Zugriffe auf Repository-Daten und -Ausgaben aus `provider/` auf `../data` und `../docs` ausrichten, ohne die in erzeugten Seiten/Metadaten sichtbaren logischen `docs/...`-Pfade zu ändern.
- Bestehende Provider-Ausgaben und ihre Formate unverändert lassen.
- Kein installierbares Python-Paket, keine Änderung an fachlicher Provider-Logik, keine Einrichtung weiterer Qualitätsgates und keine Änderungen an `data/`, `docs/` oder `notes/`.

## Ansätze

1. Eigenständiges uv-Projekt in `provider/`, Laufverzeichnis ebenfalls `provider/` (gewählt): Root-Datenpfade werden explizit mit `../` adressiert; lokale Modulimporte und Templatepfade bleiben im Provider-Projekt.
2. uv-Projekt in `provider/`, aber Start aus dem Repository-Root: Bestehende Root-Pfade blieben unverändert, jedoch entspräche das nicht dem gewünschten regulären Arbeitsverzeichnis.
3. Installierbares Python-Paket mit Modul- oder Console-Einstiegspunkt: Für den Umzug nicht erforderlich und würde die Paketstruktur über den Auftrag hinaus ändern.

## Umsetzungsvorgaben

- `provider/pyproject.toml` verwendet uv/PEP-621-Konfiguration und `provider/uv.lock` bindet die Provider-Abhängigkeiten.
- Der Workflow installiert und startet den Provider mit uv und setzt `provider/` als Arbeitsverzeichnis. Ausgaben unter `../docs` bleiben für den bestehenden Commit-Schritt im Repository sichtbar.
- Relative Verweise auf Root-`data/` und `docs/` werden in den betroffenen Provider-Modulen angepasst. Dateisystempfade für Ausgaben werden von den logischen `docs/...`-Pfaden getrennt, damit erzeugte Links/Metadaten unverändert bleiben. Provider-interne Verweise auf `templates/` bleiben relativ zum Provider-Arbeitsverzeichnis.
- Es wird weder ein uv-Workspace noch ein Paket-Build eingerichtet.

## Builder-Entscheidungen

Die genauen uv-Workflow-Kommandos und die passende aktuelle Setup-Action sind Implementierungsdetails. Die bestehende Python-Version des Workflows bleibt bei 3.12. Verifikation soll die uv-Lockdatei, die Importierbarkeit/Startbarkeit des Providers und den geänderten CI-Ablauf prüfen, ohne eine echte IBKR-Verbindung für einen Lauf zu benötigen.
