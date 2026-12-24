"""Vorgaben des Plugins. Schrift, Linie und Abstände sind im Optionsdialog änderbar."""

try:
    load_translations()  # stellt Calibre bereit, Texte in translations/
except NameError:
    pass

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
    (_('Solid'), 'durchgezogen'),
    (_('Dotted'), 'gepunktet'),
    (_('Dashed'), 'gestrichelt'),
    (_('Dash-dot'), 'strichpunkt'),
    (_('Double'), 'doppelt'),
    (_('Fading towards the edge'), 'auslaufend'),
    (_('Fading to both sides'), 'beidseitig'),
    (_('Wave'), 'welle'),
)
