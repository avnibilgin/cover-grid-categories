"""Einmaliger Umstieg von Version 0.6 und älter, die feste Listen im Code hatten.

Neue Nutzer sind davon nicht betroffen. Die Datei kann später entfallen.
"""
from calibre_plugins.raster_trenner.einstellungen import prefs
from calibre_plugins.raster_trenner.gruppen import BEREICH, werte_mit_anzahl

STAND = 7
ALTE_MODI = {'gattung': 'tags', 'autor': 'authors', 'status': '#status'}
ALTE_FOLGE = (
    'Krimi/Thriller', 'Science-Fiction', 'Fantasy', 'Klassiker', 'Roman', 'Philosophie',
    'Persönliche Entwicklung', 'Geschichte', 'Biografie', 'Sachbuch',
)
ALT_ABGEWAEHLT = ('gemeinfrei',)


def modus_umstellen():
    if prefs['modus'] in ALTE_MODI:
        prefs['modus'] = ALTE_MODI[prefs['modus']]


def bibliothek_umstellen(cache):
    """True, wenn die alte Reihenfolge in diese Bibliothek übernommen wurde."""
    if prefs['stand'] >= STAND:
        return False
    war_installiert = any(dict.__contains__(prefs, k) for k in ('modus', 'stil'))
    prefs['stand'] = STAND
    werte = dict(cache.pref('werte', {}, namespace=BEREICH))
    if not war_installiert or 'tags' in werte:
        return False
    vorhanden = werte_mit_anzahl(cache, 'tags')
    folge = [t for t in ALTE_FOLGE if t in vorhanden]
    if not folge:
        return False
    werte['tags'] = {'folge': folge, 'aus': [t for t in ALT_ABGEWAEHLT if t in vorhanden]}
    cache.set_pref('werte', werte, namespace=BEREICH)
    return True
