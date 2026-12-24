"""Ordnet jedem Buch eine Gruppe zu: {Buch-ID: (Sortierschlüssel, Überschrift)}."""
import unicodedata

from calibre.utils.icu import sort_key

from calibre_plugins.raster_trenner.werte import GATTUNGEN, KEINE_GATTUNG, STATUS_SPALTE

MODI = (
    ('', 'Keine Trennung'),
    ('gattung', 'Gattung'),
    ('autor', 'Autor (A–Z)'),
    ('status', 'Status'),
)


def anfangsbuchstabe(text):
    for zeichen in text or '':
        if zeichen.isalpha():
            zeichen = {'ı': 'I', 'ß': 'S', 'Ø': 'O', 'ø': 'O', 'Ł': 'L', 'ł': 'L'}.get(zeichen, zeichen)
            return unicodedata.normalize('NFKD', zeichen)[0].upper()
        if zeichen.isdigit():
            break
    return '#'


def nach_gattung(cache, ids):
    rang = {g.casefold(): i for i, g in enumerate(GATTUNGEN)}
    ohne = {g.casefold() for g in KEINE_GATTUNG}
    werte = cache.all_field_for('tags', ids, default_value=())
    ans = {}
    for bid in ids:
        tags = [t for t in (werte.get(bid) or ()) if t.casefold() not in ohne]
        if tags:
            tag = min(tags, key=lambda t: (rang.get(t.casefold(), len(rang)), sort_key(t)))
            ans[bid] = (0, rang.get(tag.casefold(), len(rang)), sort_key(tag)), tag
        else:
            ans[bid] = (1, 0, b''), 'Ohne Gattung'
    return ans


def nach_autor(cache, ids):
    werte = cache.all_field_for('author_sort', ids, default_value='')
    ans = {}
    for bid in ids:
        autor = werte.get(bid) or ''
        b = anfangsbuchstabe(autor)
        # innerhalb eines Buchstabens nach Autor, danach gilt die eigene Sortierung
        ans[bid] = (1 if b == '#' else 0, sort_key(b), sort_key(autor)), b
    return ans


def nach_status(cache, ids):
    fm = cache.field_metadata
    if STATUS_SPALTE not in fm:
        return {bid: ((0,), 'Ohne Status') for bid in ids}
    folge = {v: i for i, v in enumerate(fm[STATUS_SPALTE]['display'].get('enum_values', ()))}
    werte = cache.all_field_for(STATUS_SPALTE, ids, default_value=None)
    ans = {}
    for bid in ids:
        w = werte.get(bid)
        ans[bid] = ((0, folge.get(w, len(folge)), sort_key(w)), w) if w else ((1, 0, b''), 'Ohne Status')
    return ans


def gruppen(modus, cache, ids):
    f = {'gattung': nach_gattung, 'autor': nach_autor, 'status': nach_status}[modus]
    return f(cache, tuple(ids))
