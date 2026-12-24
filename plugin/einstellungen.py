"""Aussehen und gewählte Trennung (plugins/raster_trenner.json in Calibres Konfiguration).

Welche Felder und Werte gelten, steht dagegen in der Bibliothek, siehe gruppen.py.
"""
from calibre.utils.config import JSONConfig

from calibre_plugins.raster_trenner.werte import STIL

prefs = JSONConfig('plugins/raster_trenner')
prefs.defaults['modus'] = ''
prefs.defaults['stil'] = {}
prefs.defaults['stand'] = 0


def lade_stil():
    gespeichert = prefs['stil']
    return {k: gespeichert.get(k, v) for k, v in STIL.items()}


def speichere_stil(stil):
    # Nur Abweichungen merken, damit neue Vorgaben später weiter greifen
    prefs['stil'] = {k: v for k, v in stil.items() if k in STIL and v != STIL[k]}
