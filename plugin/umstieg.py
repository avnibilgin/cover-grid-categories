"""Einmaliger Umstieg von älteren Versionen.

Bis 0.8 hieß das Plugin Raster-Trenner, bis 0.6 hatte es feste Listen im Code.

Neue Nutzer sind davon nicht betroffen. Die Datei kann später entfallen.
"""
from calibre.customize.ui import find_plugin, is_disabled
from calibre.utils.config import JSONConfig

from calibre_plugins.cover_grid_categories.einstellungen import prefs
from calibre_plugins.cover_grid_categories.gruppen import BEREICH, werte_mit_anzahl

ALTER_NAME = 'Raster-Trenner'
STAND = 7
ALTE_MODI = {'gattung': 'tags', 'autor': 'authors', 'status': '#status'}
ALTE_FOLGE = (
    'Krimi/Thriller', 'Science-Fiction', 'Fantasy', 'Klassiker', 'Roman', 'Philosophie',
    'Persönliche Entwicklung', 'Geschichte', 'Biografie', 'Sachbuch',
)
ALT_ABGEWAEHLT = ('gemeinfrei',)


def altes_plugin_aktiv():
    p = find_plugin(ALTER_NAME)
    return p is not None and not is_disabled(p)


def einstellungen_uebernehmen():
    if any(dict.__contains__(prefs, k) for k in prefs.defaults):
        return
    alt = JSONConfig('plugins/raster_trenner')
    for k in prefs.defaults:
        if dict.__contains__(alt, k):
            prefs[k] = alt[k]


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
