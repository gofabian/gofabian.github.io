# Grober Plan: Monorepo, Provider, BFF und interaktive Charts

## Ziel und Vorgehen

Das bestehende Projekt wird zu einem Monorepo ausgebaut. Der Datenprovider, das BFF und das Frontend bleiben getrennte Anwendungen mit klaren Schnittstellen. Zunächst läuft alles lokal. Docker und Deployment auf einer Hetzner-VM kommen später.

Neue fachliche Features beginnen mit Cucumber-Szenarien. Diese beschreiben das erwartete Nutzerverhalten, bevor die Implementierung beginnt. Anschließend werden Feature und Systemtests umgesetzt. Typprüfungen, Code-Tests und wenige Integrationstests ergänzen die fachliche Absicherung.

## Beschlossene Entscheidungen

### Monorepo und Verzeichnisse

- Ein Monorepo ist für das Projekt ausreichend; zusätzliche Monorepo-Orchestrierungswerkzeuge sind vorerst nicht vorgesehen.
- `data/`, `docs/` und `notes/` bleiben im Repository-Root.
- Das bestehende Provider-Projekt wandert nach `provider/`, einschließlich Python-Dateien, Projektkonfiguration, Templates und `ibgateway.sh`.
- `README.md` zieht nach `provider/`.
- Das bisherige Poetry-Projekt wird zu uv migriert.
- `frontend/` und `bff/` werden eigenständige Anwendungen.
- `AGENTS.md` wird im Root sowie in `provider/`, `frontend/` und `bff/` angelegt. Root-Regeln gelten allgemein; App-Regeln ergänzen sie.
- Der bestehende GitHub-Workflow bleibt im Root und wird für den Provider-Umzug und uv angepasst.
- Der Provider muss weiterhin mit dem Repository-Root als Arbeitsverzeichnis laufen können, damit bestehende Pfade wie `data/` und `docs/` unverändert funktionieren.

### Frontend und BFF

- Frontend: **Svelte + TypeScript + Vite**.
- Chart: **Lightweight Charts**.
- BFF: **Python + FastAPI + Pydantic**.
- Provider und BFF sind getrennte Python-Projekte mit eigenen Abhängigkeiten und uv-Konfigurationen.
- Das Frontend lädt Daten ausschließlich über die BFF-API; es liest weder lokale Dateien direkt noch enthält es Kursdaten als Assets.
- Das BFF liest die Kursdaten direkt aus den vom Provider erzeugten Dateien. Eine Provider-API ist nicht vorgesehen.
- Nutzeraktionen und weitere interaktive Anwendungsdaten werden hinter dem BFF gespeichert; **SQLite** ist dafür vorgesehen.
- Die BFF-API wird typisiert. TypeScript-Typen für das Frontend werden aus dem OpenAPI-Schema generiert.
- Lokal leitet Vite API-Aufrufe an das BFF weiter.

### Tests und Qualitätsprüfungen

- Fachliche Cucumber-Szenarien, deren Schrittdefinitionen und die Systemtest-Implementierung liegen gemeinsam unter `/systemtests`.
- Cucumber-Systemtests sind Black-Box-Tests: Sie prüfen beobachtbares Verhalten über UI, HTTP-API oder eine dokumentierte Provider-Schnittstelle, nicht interne Module oder Klassen.
- Cucumber soll alle fachlichen Nutzer-Features abdecken. Wichtige fachliche Anforderungen jedes Features müssen durch Szenarien repräsentiert sein.
- Cucumber-Szenarien sind der erste Umsetzungsschritt für ein neues fachliches Feature.
- Normale Tests sichern Implementierungsdetails und Code-Logik ab. Wenige Integrationstests dienen als Smoke Tests, etwa um zu prüfen, dass zentrale Features über die API aufrufbar sind.
- Python-Code verwendet Type Annotations, die als Backpressure statisch geprüft werden.
- Vorgesehene Prüfarten sind Python-Typprüfung und Linting/Formatierung, pytest, Frontend-Typprüfung und Tests sowie Cucumber/Playwright-Systemtests.
- Provider-Systemtests müssen mit kontrollierten, reproduzierbaren Testdaten laufen und dürfen nicht von einer echten IBKR-Verbindung abhängen.

### Chart und Daten

- Der interaktive Chart zeigt oben Candlesticks, EMA5, EMA20 sowie Hoch-/Tief-Kandidaten; darunter RSI und RSI_MA.
- Indikatoren werden in Python berechnet und über das BFF zusammen mit den Kerzendaten bereitgestellt. So wird die Berechnung nicht parallel in JavaScript implementiert.
- Indikatoren werden auf vollständiger Historie berechnet, bevor ein sichtbarer Chart-Zeitraum ausgewählt wird.
- Für den Anfang lädt der Chart eine großzügige Daten-Range über die BFF-API. Dynamisches Nachladen beim Scrollen ist zunächst nicht erforderlich; ein Symbol- oder Zeitraumwechsel darf einen neuen Datensatz abrufen.
- Hochs und Tiefs werden mit einfacher, nachvollziehbarer Logik zunächst automatisch vorgeschlagen. Nutzer können Kandidaten per Klick als ignoriert/nicht ignoriert toggeln.
- Annotationen werden getrennt von Kursdaten gespeichert.
- Automatische Swing-Erkennung ist zunächst eine Heuristik und keine endgültige Marktrichtungsentscheidung.

### Betrieb und spätere Erweiterungen

- Der erste Betrieb ist lokal.
- Dockerisierung und Deployment auf einer Hetzner-VM werden nach hinten gestellt.
- HTTPS und Authentifizierung sind für den lokalen Start nicht erforderlich, müssen aber vor einem späteren externen Zugriff auf der VM umgesetzt werden.
- Benachrichtigungen sind nicht im aktuellen Fokus. Telegram mit Link zur Web-App ist als möglicher späterer erster Ansatz vorgemerkt; PWA/Web-Push bleibt eine Alternative.

## Noch offene Detailentscheidungen

- Welcher Python-Typprüfer und welche genaue Strenge werden verwendet (z. B. mypy oder Pyright)?
- Welche konkreten Ruff-Regeln, Test-Kommandos und CI-Qualitätsgates gelten?
- Wie werden uv-Konfiguration, Lockfiles und gemeinsame Entwicklungsbefehle im Monorepo organisiert?
- Wie werden Cucumber-Tests und lokale Services für Entwicklung und CI orchestriert?
- Welches öffentliche Kommando bzw. welcher Ausgabe-Vertrag wird für den Provider-Systemtest verwendet, damit Tests ohne IBKR reproduzierbar bleiben?
- Welche Endpunkte, Antwortmodelle und Versionsregeln erhält die BFF-API?
- Wie sieht das SQLite-Schema für Annotationen und weitere Nutzeraktionen aus, und wie werden Datenbankänderungen versioniert?
- Welches JSON-Format und welche Verzeichnisstruktur dienen dem BFF zum Einlesen der Provider-Dateien?
- Parquet wird nicht vorab eingeführt. Ob es später als Speicherformat im Backend sinnvoll ist, wird anhand von Datenmenge und Ladezeiten entschieden.
- Beim Swing-Algorithmus müssen unter anderem Randabschnitte ohne Nachbarabschnitte, Gleichstände, kurze Abschnitte, mehrdeutige Kandidaten und das Abwechseln von Hoch und Tief präzisiert werden.
- Der Vergleich mit einem nachfolgenden Abschnitt verwendet zukünftige Kursdaten. Swing-Bestätigung und damalige Marktrichtungsentscheidung müssen daher unterscheidbar bleiben, um Look-ahead-Bias nicht zu verschleiern.
- Der genaue Speicherort von `.python-version` nach der Aufteilung in getrennte Python-Projekte ist noch festzulegen.

## Grobe Reihenfolge

Ziel ist, möglichst früh einen kleinen, lokal ausführbaren Pfad durch Provider, BFF und Frontend samt automatischer Qualitätssicherung zu haben. Danach wird der Provider weiter gehärtet und das Chart-Feature iterativ ergänzt.

1. **Provider verschieben und Poetry zu uv migrieren**
   - Provider-Dateien einschließlich `README.md`, Python-Dateien, Templates und `ibgateway.sh` nach `provider/` verschieben.
   - `data/`, `docs/` und `notes/` im Root belassen.
   - uv-Konfiguration und Lockfile für den Provider einrichten.
   - GitHub-Workflow anpassen und den Provider weiterhin mit dem Repository-Root als Arbeitsverzeichnis ausführen.
   - **Abnahmekriterium:** Der Provider läuft lokal und in CI, ohne bestehende Pfade oder Ausgaben zu brechen.

2. **Repository-Regeln und erste Qualitätsgates einrichten**
   - `AGENTS.md` im Root sowie in `provider/`, `frontend/` und `bff/` anlegen.
   - Gemeinsame Prüfkommandos und CI-Grundlage einrichten.
   - Python-Typprüfung, Ruff und pytest für den Provider vorbereiten; die konkrete Wahl zwischen mypy und Pyright sowie die genaue Strenge festlegen.
   - **Abnahmekriterium:** Qualitätsprüfungen laufen automatisiert und melden Fehler als fehlgeschlagene CI.

3. **Cucumber-Infrastruktur und Provider-Systemtest einführen**
   - Cucumber.js und Playwright unter `/systemtests` einrichten.
   - Zuerst ein fachliches Gherkin-Szenario für ein wichtiges, beobachtbares Provider-Ergebnis schreiben.
   - Einen reproduzierbaren Testweg mit kontrollierten Daten vorsehen; keine echte IBKR-Verbindung im Systemtest.
   - Provider über einen öffentlichen Einstiegspunkt und dessen beobachtbares Ergebnis testen, nicht über interne Imports.
   - **Abnahmekriterium:** Das Szenario läuft lokal und in CI reproduzierbar.

4. **Provider typisieren und intern absichern**
   - Type Annotations ergänzen und statisch prüfen.
   - Linting/Formatierung und pytest für relevante Logik und Datenverarbeitung vervollständigen.
   - Wenige Integrationstests als Smoke Tests ergänzen.
   - **Abnahmekriterium:** Provider-Änderungen bestehen die konfigurierten Typ-, Lint- und Test-Gates.

5. **BFF-Grundgerüst erstellen**
   - Eigenständiges uv-Projekt mit FastAPI und Pydantic aufsetzen.
   - BFF liest Provider-Dateien direkt und stellt zunächst einen typisierten Chart-Daten-Endpunkt bereit.
   - SQLite und Tests für persistierte Nutzeraktionen vorbereiten.
   - **Abnahmekriterium:** BFF kann lokal starten, Testdaten lesen und die API mit Tests absichern.

6. **Frontend-Grundgerüst erstellen**
   - Svelte, TypeScript und Vite einrichten.
   - Vite lokal so konfigurieren, dass API-Aufrufe an das BFF weitergeleitet werden.
   - TypeScript-Typen aus OpenAPI generieren und Frontend-Typprüfung sowie Tests einrichten.
   - **Abnahmekriterium:** Eine minimale Seite lädt Daten ausschließlich über die BFF-API.

7. **Ersten Systemtest durch alle Services ergänzen**
   - Ein fachliches Szenario zuerst in Gherkin beschreiben, zum Beispiel: Chart-Daten für einen Sektor werden geladen und angezeigt.
   - Cucumber/Playwright prüft den vollständigen Ablauf über Frontend und BFF mit kontrollierten Provider-Daten.
   - CI startet dafür die benötigten Services und Testdaten.
   - **Abnahmekriterium:** Der Black-Box-Systemtest läuft lokal und in CI zuverlässig.

   **Meilenstein:** Nach diesem Schritt existiert ein initiales Setup aller Services mit fachlicher und technischer Backpressure.

8. **Interaktiven Chart schrittweise umsetzen**
   - Cucumber-Szenarien für jedes fachliche Nutzer-Feature zuerst ergänzen.
   - Lightweight Charts mit Kerzen, EMA5/EMA20, RSI und RSI_MA integrieren.
   - Swing-Kandidaten und Ignorieren-Toggle ergänzen; interne Erkennungslogik zusätzlich mit normalen Tests prüfen.
   - Offene Regeln anhand historischer Charts präzisieren.
   - **Abnahmekriterium:** Nutzerabläufe sind fachlich durch Cucumber und die interne Logik durch Code-Tests abgesichert.

9. **Spätere Betriebs- und Produkt-Erweiterungen**
   - Bei Bedarf Dockerisierung und Deployment auf einer Hetzner-VM ergänzen.
   - Vor externem Zugriff HTTPS und Authentifizierung einrichten.
   - Benachrichtigungen (Telegram als möglicher erster Ansatz) erst später betrachten.
