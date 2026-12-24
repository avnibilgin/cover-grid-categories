# Cover Grid Categories

[English](README.md) | **Deutsch**

Ein Calibre-Plugin, das das Titelbildraster in Gruppen teilt. Über jeder Gruppe steht eine Überschrift mit der Anzahl der Bücher und einer Trennlinie.

![Titelbildraster nach Schlagwörtern gruppiert](bilder/group-by-tags.jpg)

## Funktionen

- **Gruppieren** nach Schlagwörtern, Autor (A–Z), Serie, Bewertung, Sprache, Verlag, Datum und eigenen Spalten
- **Ohne Einrichtung nutzbar:** Das Plugin erkennt passende Spalten und alle Schlagwörter der Bibliothek selbst.
- **Eindeutige Zuordnung:** Hat ein Buch mehrere Schlagwörter, gewinnt zunächst das seltenere, weil es meist genauer ist, zum Beispiel „Krimi“ vor „Roman“.
- **Eigene Auswahl:** Felder und Werte per Häkchen abwählen, Werte durch Ziehen ordnen
- **Aussehen:** Schrift und Position der Überschrift, acht Linienarten, Farben und Abstände, mit Vorschau
- Die eigene Sortierung gilt innerhalb jeder Gruppe weiter. Autoren stehen bei „Autor (A–Z)“ immer alphabetisch, Serien nach Band.
- Geänderte Bücher wandern von selbst in ihre neue Gruppe.

## Installieren

1. `Cover-Grid-Categories.zip` unter [Releases](https://github.com/avnibilgin/cover-grid-categories/releases/latest) herunterladen.
2. In Calibre **Einstellungen → Plugins → Plugin aus Datei laden** wählen und die ZIP öffnen.
3. Den Knopf **Gruppieren** der Hauptwerkzeugleiste hinzufügen und Calibre neu starten.

Zum Aktualisieren die neue ZIP genauso laden. Die Einstellungen bleiben erhalten.

**Umstieg von Version 0.8 oder älter:** Das Plugin hieß früher „Raster-Trenner“. Entferne es zuerst unter **Einstellungen → Plugins**, lade dann die neue ZIP und starte Calibre neu. Deine Einstellungen werden übernommen.

## Benutzen

Über **Gruppieren** in der Werkzeugleiste wählst du die Trennung. **Gruppieren → Einstellungen …** öffnet zwei Reiter:

- **Gruppen:** Links legst du fest, welche Felder im Menü stehen. Rechts bestimmst du, welche Werte zählen und in welcher Reihenfolge. Hat ein Buch mehrere Werte, gilt der oberste mit Häkchen. Neue Werte kommen ans Ende einer selbst festgelegten Reihenfolge, **Automatisch ordnen** stellt die Vorgabe wieder her.
- **Aussehen:** Schrift, Trennlinie und Abstände.

![Linienarten](bilder/linienarten.png)

Die Auswahl der Gruppen wird in der jeweiligen Bibliothek gespeichert, das Aussehen gilt für alle.

## Gut zu wissen

- Benötigt Calibre 9. Getestet mit 9.21 unter Linux.
- Calibres Programmdateien bleiben unverändert. Das Plugin erweitert das Raster nur im Arbeitsspeicher, deshalb können nach größeren Calibre-Updates Anpassungen nötig sein.
- Oberfläche auf Deutsch und Englisch. Das Plugin richtet sich nach der Sprache von Calibre.
- Weitere Sprachen sind willkommen: `plugin/translations/de.po` kopieren und übersetzen.
- `python3 packen.py` baut die ZIP aus dem Ordner `plugin` und benötigt `msgfmt` (GNU gettext).

## Lizenz

[GPL v3](LICENSE), wie Calibre selbst.

Das Bildschirmfoto zeigt gemeinfreie Klassiker mit Covern von [Standard Ebooks](https://standardebooks.org). Die Buch-Optik ist eine Option von Calibre selbst.
