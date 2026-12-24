"""Erkennt gruppierbare Felder und ordnet jedem Buch eine Gruppe zu."""
import unicodedata

from calibre.ebooks.metadata import rating_to_stars
from calibre.utils.date import UNDEFINED_DATE, as_local_time
from calibre.utils.icu import sort_key
from calibre.utils.localization import calibre_langcode_to_name

try:
    load_translations()  # stellt Calibre bereit, Texte in translations/
except NameError:
    pass

# Einstellungen liegen in der Bibliothek selbst, denn jede hat andere Spalten und Schlagwörter.
BEREICH = 'RasterTrenner'  # früherer Name des Plugins, bleibt wegen der gespeicherten Auswahl

EINGEBAUT = ('authors', 'tags', 'series', 'rating', 'languages', 'publisher', 'pubdate', 'timestamp')
ANFANGS_VERSTECKT = {'publisher', 'pubdate', 'timestamp'}


# Felder {{{
def felder(cache):
    """Alle Felder, nach denen sich gruppieren lässt: {Feld: Anzeigename}."""
    fm = cache.field_metadata
    ans = {f: fm[f]['name'] or f for f in EINGEBAUT if f in cache.fields}
    eigene = fm.custom_field_metadata(include_composites=False)
    for f, m in sorted(eigene.items(), key=lambda x: sort_key(x[1]['name'])):
        if f in cache.fields and (m['is_category'] or m['datatype'] in ('datetime', 'bool')):
            ans[f] = m['name']
    if 'authors' in ans:
        ans['authors'] += ' (A–Z)'
    return ans


def hat_werteliste(cache, feld):
    """Felder, deren Werte sich im Dialog abwählen und ordnen lassen."""
    if feld == 'tags':
        return True
    return feld.startswith('#') and cache.field_metadata[feld]['datatype'] in ('text', 'enumeration')


def menue_felder(cache):
    wahl = cache.pref('menue', {}, namespace=BEREICH)
    return {f: name for f, name in felder(cache).items() if wahl.get(f, f not in ANFANGS_VERSTECKT)}
# }}}


# Werte {{{
def werte_mit_anzahl(cache, feld):
    namen = cache.get_id_map(feld)
    anzahl = cache.get_usage_count_by_id(feld)
    return {name: anzahl[i] for i, name in namen.items() if anzahl.get(i)}


def automatische_folge(cache, feld, anzahl):
    m = cache.field_metadata[feld]
    if m['datatype'] == 'enumeration':
        rang = {v: i for i, v in enumerate(m['display'].get('enum_values', ()))}
        return sorted(anzahl, key=lambda v: (rang.get(v, len(rang)), sort_key(v)))
    if m['is_multiple'] and not m['display'].get('is_names'):
        # Seltene Werte sind meist genauer: „Krimi“ soll vor „Roman“ gewinnen.
        return sorted(anzahl, key=lambda v: (anzahl[v], sort_key(v)))
    return sorted(anzahl, key=sort_key)


def werteliste(cache, feld, wahl=None):
    """Geordnete Liste aus (Wert, Anzahl, aktiv). wahl ersetzt die gespeicherte Auswahl."""
    if wahl is None:
        wahl = cache.pref('werte', {}, namespace=BEREICH).get(feld, {})
    anzahl = werte_mit_anzahl(cache, feld)
    folge = automatische_folge(cache, feld, anzahl)
    if wahl.get('folge'):
        rang = {v.casefold(): i for i, v in enumerate(wahl['folge'])}
        folge.sort(key=lambda v: rang.get(v.casefold(), len(rang)))  # Neue Werte kommen ans Ende
    aus = {v.casefold() for v in wahl.get('aus', ())}
    return [(v, anzahl[v], v.casefold() not in aus) for v in folge]
# }}}


# Gruppen {{{
OHNE = (1,)


def anfangsbuchstabe(text):
    for zeichen in text or '':
        if zeichen.isalpha():
            zeichen = {'ı': 'I', 'ß': 'S', 'Ø': 'O', 'ø': 'O', 'Ł': 'L', 'ł': 'L'}.get(zeichen, zeichen)
            return unicodedata.normalize('NFKD', zeichen)[0].upper()
        if zeichen.isdigit():
            break
    return '#'


def nach_autor(cache, feld, ids):
    werte = cache.all_field_for('author_sort', ids, default_value='')

    def gruppe(bid):
        autor = werte.get(bid) or ''
        b = anfangsbuchstabe(autor)
        # innerhalb eines Buchstabens nach Autor, danach gilt die eigene Sortierung
        return (0, b == '#', sort_key(b), sort_key(autor)), b
    return gruppe


def nach_serie(cache, feld, ids):
    werte = cache.all_field_for(feld, ids)
    band = cache.all_field_for(feld + '_index', ids, default_value=1.0)

    def gruppe(bid):
        w = werte.get(bid)
        return ((0, sort_key(w), band.get(bid) or 0), w) if w else None
    return gruppe


def nach_bewertung(cache, feld, ids):
    werte = cache.all_field_for(feld, ids)
    halbe = cache.field_metadata[feld]['display'].get('allow_half_stars', False)

    def gruppe(bid):
        w = werte.get(bid)
        if not w:
            return None
        if not halbe:
            w = w // 2 * 2
        return ((0, -w), rating_to_stars(w, halbe)) if w else None
    return gruppe


def nach_jahr(cache, feld, ids):
    werte = cache.all_field_for(feld, ids)

    def gruppe(bid):
        w = werte.get(bid)
        if w is None or w.year <= UNDEFINED_DATE.year:
            return None
        jahr = as_local_time(w).year
        return (0, -jahr), str(jahr)
    return gruppe


def nach_ja_nein(cache, feld, ids):
    werte = cache.all_field_for(feld, ids)
    name = cache.field_metadata[feld]['name']

    def gruppe(bid):
        w = werte.get(bid)
        return None if w is None else ((0, not w), (_('{}: Yes') if w else _('{}: No')).format(name))
    return gruppe


def nach_sprache(cache, feld, ids):
    werte = cache.all_field_for(feld, ids, default_value=())

    def gruppe(bid):
        w = werte.get(bid)
        if not w:
            return None
        name = calibre_langcode_to_name(w[0])
        return (0, sort_key(name)), name
    return gruppe


def nach_text(cache, feld, ids):
    werte = cache.all_field_for(feld, ids)

    def gruppe(bid):
        w = werte.get(bid)
        return ((0, sort_key(w)), w) if w else None
    return gruppe


def nach_werteliste(cache, feld, ids):
    werte = cache.all_field_for(feld, ids)
    rang = {v.casefold(): i for i, (v, _, aktiv) in enumerate(werteliste(cache, feld)) if aktiv}
    # Bei Personen zählt die erstgenannte, solange keine eigene Reihenfolge festgelegt ist.
    personen = cache.field_metadata[feld]['display'].get('is_names') and not cache.pref(
        'werte', {}, namespace=BEREICH).get(feld, {}).get('folge')

    def gruppe(bid):
        w = werte.get(bid) or ()
        w = [v for v in ((w,) if isinstance(w, str) else w) if v.casefold() in rang]
        if not w:
            return None
        v = w[0] if personen else min(w, key=lambda v: rang[v.casefold()])
        return (0, rang[v.casefold()]), v
    return gruppe


def gruppen(feld, cache, ids):
    """{Buch-ID: (Sortierschlüssel, Überschrift)}. Bücher ohne Wert kommen ans Ende."""
    ids = tuple(ids)
    m = cache.field_metadata[feld]
    if feld == 'authors':
        f = nach_autor
    elif feld == 'languages':
        f = nach_sprache
    elif hat_werteliste(cache, feld):
        f = nach_werteliste
    else:
        f = {
            'series': nach_serie, 'rating': nach_bewertung, 'datetime': nach_jahr, 'bool': nach_ja_nein,
        }.get(m['datatype'], nach_text)
    gruppe = f(cache, feld, ids)
    ohne = OHNE, {'datetime': _('No date'), 'bool': _('{}: Not set')}.get(m['datatype'], _('No {}')).format(m['name'])
    return {bid: gruppe(bid) or ohne for bid in ids}
# }}}
