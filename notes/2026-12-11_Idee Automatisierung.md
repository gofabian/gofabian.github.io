# Idee: Trading schrittweise automatisieren

## Aktuelle Vorgehensweise

1. Signale über `main.py` generieren – im Backtest Tag für Tag oder live mit der letzten Kerze.
2. Sektoren anhand ihrer Marktrichtung auf 1d prüfen.
3. Signale auf Aktien aus Sektoren mit Long-Marktrichtung begrenzen.
4. Bei einer Aktie Trendrichtung auf 1d und 195m sowie das Signal auf 195m prüfen.
5. Über den Trade entscheiden.
6. Trading-Plan ausfüllen und Trade in IBKR Workstation aufsetzen.
7. Trading-Journal ausfüllen.
8. Nach Orderausführung 50%-Verkaufsorder aufsetzen und Trading-Plan/Journal kommentieren.
9. Nach jeder Kerze den Stop nachsetzen und den Trading-Plan kommentieren.
10. Nach Ausführung der 50%-Verkaufsorder den Stoploss halbieren und Trading-Plan/Journal kommentieren.
11. Nach Ausführung den Stoploss der 50%-Verkaufsorder canceln und Trading-Plan/Journal kommentieren.

Aktuelle Werkzeuge:

- `stocks.gofabian.de`, manuelles Ausführen von `main.py`
- Markdown für den Trading-Plan
- Excel für das Trading-Journal
- TradingView für manuelle Chartanalyse
- IBKR Workstation für Orders

Im Projekt lädt `source.py` Kursdaten über IBKR; `indication.py` berechnet unter anderem EMA- und RSI-Indikatoren. `main.py` aktualisiert Daten und Website-Ausgaben.

## Bisherige Automatisierungsidee

Schrittweise vorgehen und zunächst keine vollautomatischen Live-Orders ausführen:

1. Analyse nachvollziehbar darstellen: Kandidatenliste mit Sektorstatus, Aktien-Trend auf 1d/195m, 195m-Signal, erfüllten/nicht erfüllten Regeln und Kerzenzeitpunkt.
2. Kandidaten samt Chart und Prüfergebnissen auf der Website anzeigen; manuelle Aktionen wie „prüfen“, „Trade planen“ oder „ablehnen“ anbieten.
3. Trading-Plan aus strukturierten Kandidatendaten erzeugen.
4. Trade-Ereignisse an einer Stelle erfassen und daraus Plan/Journal bzw. Excel-Export erzeugen, damit Daten nicht doppelt in Markdown und Excel gepflegt werden.
5. IBKR zunächst nur zum Einlesen offener Positionen/Orders nutzen; Orderentwürfe später mit manueller Freigabe erstellen.
6. Erst nach Tests im Paper-Trading weitere Orderautomatisierung erwägen. Schutzmaßnahmen wie maximale Positionsgröße, Abgleich offener Orders, eindeutige Order-IDs und manueller Not-Aus vorsehen.

Trade-Management kann später als Zustandsablauf modelliert werden, z. B. geplant → Einstieg ausgeführt → Teilverkaufsorder offen → Teilverkauf ausgeführt → Stop angepasst. Aktionen und Kommentare sollten mit Zeitstempel in einer chronologischen Trade-Historie gespeichert werden.

## Sektor-Marktrichtung: bisher beschriebene Regeln

- Zeiteinheit: **1d**.
- Jeder Sektor-ETF wird einzeln betrachtet.
- Hochs und Tiefs werden grundsätzlich zwischen den EMA5/EMA20-Schnittpunkten gesucht.
- Pro Abschnitt grundsätzlich höchstens ein Hoch und ein Tief; Hochs und Tiefs wechseln sich ab.
- Bei der Auswahl sind derzeit das höchste Hoch bzw. tiefste Tief maßgeblich; die manuelle Einschätzung, welche Punkte „kaum sichtbar“ und deshalb zu ignorieren sind, ist noch nicht formalisiert.
- Mindestens etwa 2–3 Kerzen sind ein Beispiel für die visuelle Beurteilung eines Swing-Punkts, noch keine endgültige feste Regel.
- Aufwärtstrend: höhere Hochs und höhere Tiefs.
- Ein tieferes Hoch während einer Aufwärtsbewegung markiert einen Seitwärtstrend. Seine Grenzen sind das Hoch vor dem tieferen Hoch und das davorliegende Tief.
- Bei einem Abwärtstrend gilt die Seitwärtsregel spiegelbildlich.
- Ein Docht über/unter eine Seitwärtsgrenze genügt beim 1d-Sektor-Chart als Durchbruch; Schlusskursbestätigung ist nicht erforderlich.
- Nach Durchbruch der Grenzen wird die Bewegung wieder als Aufwärts- bzw. Abwärtstrend eingeordnet.
- Eine Bewegung im Allzeithoch- oder 52-Wochen-Hoch-Bereich kann ebenfalls als gültige Aufwärtsbewegung betrachtet werden. Die genaue Regel ist noch unklar.
- Für einen Trade in einer Aktie muss **immer EMA5 > EMA20** gelten. Die Hoch-/Allzeithoch-Ausnahme hebt diese EMA-Bedingung nicht auf.
- Erst wenn die Sektor-Marktrichtung Long ist, werden Aktien des Sektors auf Signale geprüft.

## Datengrundlage für die manuelle Swing-Auswahl

Beim manuellen Backtesting auf Basis von `docs/index.html` sollen künftig die eigenen Hoch-/Tief-Markierungen erfasst werden. Das ist der vorgeschlagene nächste Schritt, bevor die Swing-Erkennung automatisiert wird.

Mögliche Annotationen pro Chart:

- Sektor-ETF/Symbol und Kerzendatum
- Typ: Hoch oder Tief
- Relevanz: ausgewählt oder bewusst ignoriert
- optionaler Grund fürs Ignorieren (z. B. zu klein/kein klarer Swing)
- optional zugehöriger Trend- oder Seitwärtsabschnitt
- Marktrichtungsentscheidung zu diesem Zeitpunkt: Aufwärtstrend, Seitwärts, Abwärtstrend oder unklar
- bei Seitwärtsbewegungen die beiden Grenzen

Die Markierungen und Entscheidung müssen so gespeichert werden, wie sie zum damaligen Zeitpunkt bekannt waren. Keine späteren Kursdaten für frühere Entscheidungen verwenden (Look-ahead-Bias vermeiden).

Später kann das System Swing-Punkte automatisch vorschlagen, die der Nutzer im Chart bestätigt, verschiebt oder verwirft. Die Abweichungen zwischen Vorschlag und manueller Auswahl sind besonders wertvolle Beispiele, um die Regeln zu verfeinern. Zunächst soll es also eine assistierte, nachvollziehbare Entscheidung sein – nicht eine vermeintlich eindeutige vollautomatische Klassifizierung.

## Offene Fragen

1. Wie genau wird ein relevantes Hoch/Tief ausgewählt, wenn es mehrere lokale Extrempunkte zwischen EMA-Schnittpunkten gibt? „Höchstes Hoch/tiefstes Tief“ und „höchstens ein Hoch/Tief pro Abschnitt, abwechselnd“ müssen für alle möglichen Abläufe präzisiert werden.
2. Wie formalisiert man „kaum sichtbare“ Hochs/Tiefs? Denkbare Ansätze (noch nicht beschlossen): Mindestbewegung in Prozent/ATR, Mindestanzahl Kerzen oder manuelle Bestätigung.
3. Was bedeutet konkret „zuletzt 52W-Hoch oder Allzeithoch erreicht, danach kein tieferes Hoch“? Insbesondere: welcher Zeitraum gilt als „danach“, und wie wird ein relevantes/tieferes Hoch bestimmt?
4. Welche Datenhistorie wird für ein Allzeithoch verwendet und wie werden Datenlücken bzw. Änderungen der ETF-Historie behandelt?

## Empfohlener nächster Umsetzungsschritt

Interaktive Hoch-/Tief-Markierungen und Speicherung der manuellen Marktrichtungsentscheidung in den Backtest-Charts ergänzen. Danach automatische Swing-Kandidaten als Vorschläge einblenden und anhand der gesammelten Beispiele vergleichen. Live-Orderautomatisierung ist ein späterer Schritt.
