# Raster-Trenner

Ein Calibre-Plugin, das das Titelbildraster in Gruppen teilt. Über jeder Gruppe steht eine Überschrift mit der Anzahl der Bücher und einer Trennlinie.

![Linienarten](bilder/linienarten.png)

## Funktionen

- Gruppieren nach **Schlagwörtern**, **Autor (A–Z)**, Serie, Bewertung, Sprache, Verlag, Datum und **eigenen Spalten**. Passende Spalten erkennt das Plugin selbst.
- Hat ein Buch mehrere Schlagwörter, gewinnt zunächst das seltenere, weil es meist genauer ist: „Krimi“ vor „Roman“.
- Schlagwörter und Werte lassen sich per Häkchen abwählen und durch Ziehen ordnen
- Die eigene Sortierung gilt innerhalb jeder Gruppe weiter. Bei „Autor (A–Z)“ stehen die Autoren immer alphabetisch.
- Geänderte Bücher wandern von selbst in ihre neue Gruppe
- Einstellbar: Schriftart, Größe, Stärke, Farbe und Position der Überschrift, Art, Farbe, Stärke, Länge und Deckkraft der Linie, Abstände

## Installieren

1. `Raster-Trenner.zip` unter „Releases“ herunterladen oder mit `python3 packen.py` selbst packen.
2. In Calibre **Einstellungen → Plugins → Plugin aus Datei laden** wählen und die ZIP öffnen.
3. Den Knopf der Hauptwerkzeugleiste hinzufügen und Calibre neu starten.
4. Über **Gruppieren** die Trennung wählen. **Einstellungen …** öffnet die Einstellungen.

## Anpassen

Unter **Gruppieren → Einstellungen …** gibt es zwei Reiter:

- **Gruppen:** welche Felder im Menü stehen, welche Werte zählen und in welcher Reihenfolge. Der oberste Wert mit Häkchen bestimmt die Gruppe eines Buches. Neue Werte kommen ans Ende einer selbst festgelegten Reihenfolge.
- **Aussehen:** Schrift, Trennlinie und Abstände, mit Vorschau.

Die Auswahl der Gruppen wird in der jeweiligen Bibliothek gespeichert, das Aussehen gilt für alle.

## Technik

Calibres Raster kennt nur gleich große Felder. Das Plugin berechnet die Positionen deshalb selbst und ersetzt dafür Methoden von `GridView` und `View` im Arbeitsspeicher. Calibres Dateien bleiben unverändert, und ohne Trennung läuft der Originalcode.

Getestet mit Calibre 9.21 unter Linux. Nach größeren Calibre-Updates können Anpassungen nötig sein.

| Datei | Aufgabe |
|---|---|
| `action.py` | Menü und Umschalten |
| `raster.py` | Anordnung, Zeichnen, Maus und Tastatur |
| `gruppen.py` | erkennt Felder und ordnet Bücher ihrer Gruppe zu |
| `dialog.py` | Einstellungsdialog mit Vorschau |
| `einstellungen.py` | Laden und Speichern |
| `werte.py` | Vorgaben für das Aussehen |
| `umstieg.py` | übernimmt einmalig die Einstellungen aus Version 0.6 |

## Lizenz

[GPL v3](LICENSE), wie Calibre selbst.
