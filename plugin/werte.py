"""Vorgaben des Plugins. Schrift, Linie und Abstände sind im Optionsdialog änderbar."""

STIL = {
    'schriftart': '',                # leer = Schrift von Calibre
    'schrift_prozent': 155,          # Größe im Verhältnis zur Calibre-Schrift
    'schrift_staerke': 600,          # 400 normal, 600 halbfett, 700 fett
    'schrift_kursiv': False,
    'schriftfarbe': '',              # leer = automatisch passend zum Hintergrund
    'position': 'links',             # links, mitte oder rechts
    'linien_art': 'durchgezogen',    # siehe LINIENARTEN
    'linien_farbart': 'schrift',     # schrift oder eigene
    'linien_farbe': '#ffffff',       # gilt nur bei "eigene"
    'linien_staerke': 1,             # Pixel
    'linien_laenge': 100,            # Prozent der freien Breite
    'linien_deckkraft': 35,          # Prozent
    'anzahl_zeigen': True,
    'abstand_oben': 12,              # Pixel über der Überschrift
    'abstand_unten': 18,             # Pixel unter der Überschrift
}

LINIENARTEN = (
    ('Durchgezogen', 'durchgezogen'),
    ('Gepunktet', 'gepunktet'),
    ('Gestrichelt', 'gestrichelt'),
    ('Strich-Punkt', 'strichpunkt'),
    ('Doppelt', 'doppelt'),
    ('Auslaufend zum Rand', 'auslaufend'),
    ('Auslaufend nach beiden Seiten', 'beidseitig'),
    ('Welle', 'welle'),
)

# Hat ein Buch mehrere Schlagwörter, zählt das erste aus dieser Liste.
# Die Liste bestimmt auch die Reihenfolge der Gruppen im Raster.
GATTUNGEN = [
    'Krimi/Thriller',
    'Science-Fiction',
    'Fantasy',
    'Klassiker',
    'Roman',
    'Philosophie',
    'Persönliche Entwicklung',
    'Geschichte',
    'Biografie',
    'Sachbuch',
]

# Diese Schlagwörter sind keine Gattung.
KEINE_GATTUNG = ['gemeinfrei']

# Suchname der eigenen Status-Spalte
STATUS_SPALTE = '#status'
