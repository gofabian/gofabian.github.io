# Interaktiver Chart für manuelle Swing-Prüfung

## Ziel

Backtest-Charts sollen interaktiv im Browser angezeigt werden. Hochs und Tiefs werden zunächst mit einfacher, nachvollziehbarer Logik automatisch vorgeschlagen. Der Nutzer kann einzelne Vorschläge mit einem Klick als „ignoriert“ markieren und mit einem weiteren Klick wieder aktivieren.

Die automatische Erkennung ist eine Unterstützung und keine endgültige Marktrichtungsentscheidung. Die manuelle Auswahl soll gespeichert werden, damit die Regeln später anhand konkreter Beispiele verbessert werden können.

## Technischer Ansatz

- **Lightweight Charts** für die Darstellung und Interaktion mit dem Finanzchart verwenden.
- Die Chart-Oberfläche mit JavaScript/TypeScript ergänzen.
- Kursdaten und Indikatoren weiterhin mit Python berechnen und dem Browser als vorbereitete, statische Chart-Daten bereitstellen.
- Für den ersten Schritt eine großzügige Daten-Range oder die gesamten verfügbaren Daten laden. Ein Wechsel des Symbols oder Zeitraums darf den Chart-Datensatz neu laden; dynamisches Nachladen während des Scrollens ist zunächst nicht erforderlich.
- Manuelle Annotationen getrennt von den Kursdaten speichern. Pro Annotation mindestens Symbol, Zeiteinheit, Kerzendatum, Typ (Hoch/Tief) und Status (aktiv/ignoriert) festhalten.

## Chart-Aufbau

Zwei synchronisierte Charts übereinander:

1. **Oben:** Candlesticks, EMA5, EMA20 sowie automatisch erkannte Hochs und Tiefs.
2. **Darunter:** RSI und RSI_MA.

Die Zeitachse soll zwischen beiden Charts synchron sein. Der Nutzer soll den Chart verschieben und zoomen sowie die Kerzendaten per Crosshair untersuchen können.

## Einfache Erkennung von Hochs und Tiefs

- EMA5/EMA20-Kreuzungen teilen die Historie in Abschnitte.
- Für jeden Abschnitt werden zunächst das höchste Hoch und das tiefste Tief als Kandidaten ermittelt.
- Eine einfache Nachbarabschnitts-Prüfung kann helfen, Kandidaten als Hoch oder Tief einzuordnen. Die genaue Zuordnung und das erzwungene Abwechseln von Hoch und Tief müssen anhand realer Charts überprüft werden.
- Mehrdeutige Fälle sollen sichtbar bleiben, statt durch eine komplizierte Regel verborgen zu werden.
- Der Nutzer kann auf einen Kandidaten klicken, um zwischen aktiv und ignoriert umzuschalten. Der Status soll visuell klar erkennbar sein und gespeichert werden.

Die Regel ist zunächst eine Heuristik und muss noch präzisiert werden: etwa für den ersten und letzten Abschnitt ohne zwei Nachbarn, Gleichstände, kurze Abschnitte und Fälle, in denen sowohl Hoch- als auch Tief-Kandidat plausibel sind.

Ein Vergleich mit dem nachfolgenden Abschnitt verwendet zukünftige Kursdaten. Das ist bei einer rückblickenden Swing-Klassifizierung möglich, darf aber nicht mit einer Marktrichtungsentscheidung verwechselt werden, die zum damaligen Zeitpunkt bereits bekannt war. Falls relevant, soll der Zeitpunkt der Bestätigung getrennt vom Datum des Swing-Punkts gespeichert werden.

## Indikatoren, Datenformat und Laden von Zeitbereichen

Indikatoren sollen zunächst in Python berechnet und zusammen mit den Kerzendaten ausgeliefert werden. So bleiben die angezeigten Werte konsistent mit der bestehenden Berechnung in `indication.py`; eine zweite Implementierung in JavaScript wird vermieden. `RSI_MA` entspricht dabei dem aktuell als `rsi_sma` berechneten RSI-Durchschnitt.

Indikatoren sollen auf der vollständigen verfügbaren Historie berechnet werden, bevor für den Chart eine Teil-Range ausgewählt wird. Andernfalls fehlen am Beginn des angezeigten Zeitraums vorherige Kerzen und die Werte können abweichen. Das ist besonders für den RSI relevant; die bestehende Implementierung weist auf rund 200 benötigte Datenpunkte hin.

Die aktuellen Kursdaten liegen als JSON pro Symbol vor. Für den ersten Prototyp soll zunächst gemessen werden, ob die gesamten Daten oder eine großzügige Range praktikabel geladen werden können. Eine API und dynamisches Nachladen beim Scrollen sind für diesen Schritt nicht erforderlich.

Parquet bleibt eine mögliche Option, falls JSON-Datenmenge oder Ladezeit problematisch werden. Ein Wechsel ist nicht automatisch erforderlich: Effiziente Bereichsabfragen hängen auch von Dateiaufteilung, Partitionierung und Leseimplementierung ab. Falls nötig, kann Parquet als Speicherformat im Backend geprüft werden; der Browser kann weiterhin vorbereitete JSON-Daten erhalten. Manuelle Annotationen sollen unabhängig vom Kursdatenformat gespeichert bleiben.

## Umsetzung in Schritten

1. Lightweight-Charts-Prototyp mit Kerzen, EMA5, EMA20, RSI und RSI_MA erstellen.
2. Einfache Abschnittsbildung und Hoch-/Tief-Kandidaten für einen Sektor-ETF darstellen.
3. Kandidaten per Klick als ignoriert/nicht ignoriert toggeln und den Status lokal speichern.
4. Erkennung an historischen Charts prüfen und die offenen Regeln präzisieren.
5. Ladezeiten und Datenmenge messen und danach entscheiden, ob JSON genügt oder Parquet als Backend-Speicherformat benötigt wird.
