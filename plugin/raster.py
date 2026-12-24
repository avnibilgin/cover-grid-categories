"""Erweitert Calibres Titelbildraster um Überschriftenzeilen.

Calibres Raster (GridView, ein QListView) kennt nur gleich große Felder. Solange
eine Trennung aktiv ist, berechnet dieses Modul alle Positionen selbst: Zeichnen,
Klicken, Scrollen und Tastatur. Ohne Trennung läuft überall der Originalcode.
Calibres Dateien werden dabei nicht verändert, nur die Klassen im Arbeitsspeicher.
"""
from bisect import bisect_right
from functools import wraps

from qt.core import (
    QAbstractItemView, QBrush, QColor, QCursor, QFont, QFontMetrics, QItemSelection, QItemSelectionModel, QLinearGradient,
    QListView, QModelIndex, QPainter, QPainterPath, QPalette, QPen, QPoint, QRect, QRegion, QStyle,
    QStyleOptionViewItem, Qt,
)

from calibre.db.view import View
from calibre.gui2.library.alternate_views import GridView

from calibre_plugins.cover_grid_categories.gruppen import gruppen
from calibre_plugins.cover_grid_categories.werte import STIL

modus = ''
stil = dict(STIL)


# Sortierung {{{
def feld_fuer(view):
    """Aktives Feld oder '', auch wenn eine andere Bibliothek die Spalte nicht hat."""
    return modus if modus and modus in view.cache.fields else ''


def vergiss_gruppen(view):
    view._rt_stand = None


def namen_fuer(view, ids):
    """Gruppen, wie sie bei der letzten Sortierung galten. Neue Bücher kommen dazu."""
    stand = getattr(view, '_rt_stand', None)
    if stand is None or stand[0] != modus:
        stand = view._rt_stand = (modus, {})
    fehlt = [i for i in ids if i not in stand[1]]
    if fehlt:
        stand[1].update(gruppen(modus, view.cache, fehlt))
    return stand[1]


def ist_veraltet(view):
    if not feld_fuer(view):
        return False
    ids = view._map_filtered
    alt = namen_fuer(view, ids)
    neu = gruppen(modus, view.cache, ids)
    if any(alt[i] != neu[i] for i in ids):
        return True
    return any(neu[a][0] > neu[b][0] for a, b in zip(ids, ids[1:]))


def patch_sortierung():
    original = View._do_sort

    @wraps(original)
    def _do_sort(self, ids_to_sort, *a, **kw):
        ans = original(self, ids_to_sort, *a, **kw)
        if feld_fuer(self):
            neu = gruppen(modus, self.cache, ans)
            namen_fuer(self, ()).update(neu)
            ans = sorted(ans, key=lambda i: neu[i][0])  # stabil: eigene Sortierung bleibt innerhalb der Gruppe
        return ans

    View._do_sort = _do_sort
# }}}


class Anordnung:
    """Positionen aller Überschriften und Bücher in Inhaltskoordinaten."""

    def __init__(self, namen, breite, feld, abstand, kopf_hoehe):
        self.anzahl = len(namen)
        self.w, self.h = feld.width(), feld.height()
        self.abstand = abstand
        # Calibre lässt um jedes Feld herum Platz, zwischen zwei Büchern also doppelt
        self.schritt_x, self.schritt_y = self.w + 2 * abstand, self.h + 2 * abstand
        self.spalten = max(1, breite // self.schritt_x)
        self.kopf_hoehe = kopf_hoehe
        self.gruppen = []  # (erste Zeile, Anzahl, y der Überschrift, Name)
        start = 0
        for i in range(1, len(namen) + 1):
            if i == len(namen) or namen[i] != namen[start]:
                self.gruppen.append([start, i - start, 0, namen[start]])
                start = i
        self.zeilen = []  # (y, erstes Buch, Anzahl)
        y = 0
        for g in self.gruppen:
            g[2] = y
            y += kopf_hoehe
            for erstes in range(g[0], g[0] + g[1], self.spalten):
                self.zeilen.append((y, erstes, min(self.spalten, g[0] + g[1] - erstes)))
                y += self.schritt_y
        self.hoehe = y if self.zeilen else 0
        self._y = [z[0] for z in self.zeilen]
        self._erstes = [z[1] for z in self.zeilen]
        self._kopf_y = [g[2] for g in self.gruppen]

    def zeile_von(self, buch):
        return bisect_right(self._erstes, buch) - 1

    def rechteck(self, buch):
        y, erstes, _ = self.zeilen[self.zeile_von(buch)]
        return QRect(self.abstand + (buch - erstes) * self.schritt_x, y, self.w, self.h)

    def buch_bei(self, x, y):
        z = bisect_right(self._y, y) - 1
        if z < 0:
            return -1
        oben, erstes, n = self.zeilen[z]
        spalte, rest = divmod(x - self.abstand, self.schritt_x)
        if y - oben >= self.h or not 0 <= spalte < n or rest >= self.w:
            return -1
        return erstes + spalte

    def buecher_in(self, r):
        for z in range(max(0, bisect_right(self._y, r.top()) - 1), len(self.zeilen)):
            y, erstes, n = self.zeilen[z]
            if y > r.bottom():
                break
            for b in range(erstes, erstes + n):
                if self.rechteck(b).intersects(r):
                    yield b

    def koepfe_in(self, r):
        for g in range(max(0, bisect_right(self._kopf_y, r.top()) - 1), len(self.gruppen)):
            if self.gruppen[g][2] > r.bottom():
                break
            if self.gruppen[g][2] + self.kopf_hoehe >= r.top():
                yield self.gruppen[g]


def kopf_schrift(basis, st):
    f = QFont(basis)
    if st['schriftart']:
        f.setFamily(st['schriftart'])
    faktor = st['schrift_prozent'] / 100
    if f.pixelSize() > 0:
        f.setPixelSize(max(6, round(f.pixelSize() * faktor)))
    else:
        f.setPointSizeF(max(5, f.pointSizeF() * faktor))
    f.setWeight(QFont.Weight(st['schrift_staerke']))
    f.setItalic(st['schrift_kursiv'])
    return f


def kopf_hoehe(schrift, st):
    return QFontMetrics(schrift).height() + st['abstand_oben'] + st['abstand_unten']


def farben(raster, st):
    """Farbe von Schrift und Linie."""
    pal = raster.palette()
    schrift = QColor(st['schriftfarbe'] or pal.color(QPalette.ColorRole.Text))
    linie = QColor(st['linien_farbe'] if st['linien_farbart'] == 'eigene' else schrift)
    linie.setAlphaF(linie.alphaF() * st['linien_deckkraft'] / 100)
    return schrift, linie


def anordnung(raster):
    """Aktuelle Anordnung oder None, wenn das Originalraster gelten soll."""
    if not modus:
        return None
    db = getattr(raster.model(), 'db', None)
    if db is None:
        return None
    view = db.data
    if not feld_fuer(view):
        return None
    ids = view._map_filtered
    schrift = kopf_schrift(raster.font(), stil)
    kopf = kopf_hoehe(schrift, stil)
    feld = raster.delegate.item_size
    schluessel = (modus, raster.viewport().width(), feld.width(), feld.height(), raster.spacing(), kopf)
    alt = getattr(raster, '_rt_cache', None)
    if alt is not None and alt[0] == schluessel and alt[1] is ids:
        return alt[2]
    namen = namen_fuer(view, ids)
    ans = Anordnung([namen[i][1] for i in ids], schluessel[1], feld, raster.spacing(), kopf)
    raster._rt_cache = schluessel, ids, ans
    return ans


def zeichne_kopf(raster, painter, a, gruppe, versatz):
    _, anzahl, y, name = gruppe
    d = raster.delegate
    links = a.abstand + d.MARGIN
    rechts = a.spalten * a.schritt_x - a.abstand - d.MARGIN
    if d.book_look is not None:
        links += d.book_look.padding.left
        rechts -= d.book_look.padding.right
    zeichne_ueberschrift(raster, painter, stil, links, rechts, y - versatz, name, anzahl)


def zeichne_ueberschrift(raster, painter, st, links, rechts, y, name, anzahl):
    """Zeichnet eine Überschrift. Auch die Vorschau im Dialog benutzt diese Funktion."""
    schrift = kopf_schrift(raster.font(), st)
    fm = QFontMetrics(schrift)
    grundlinie = y + st['abstand_oben'] + fm.ascent()
    farbe, linie = farben(raster, st)
    painter.setFont(schrift)
    painter.setPen(farbe)
    text = fm.elidedText(name, Qt.TextElideMode.ElideRight, max(50, rechts - links - 100))
    luecke = QFontMetrics(raster.font()).height() * 3 // 4
    klein = QFont(raster.font())
    zahl = str(anzahl) if st['anzahl_zeigen'] else ''
    breite_text = fm.horizontalAdvance(text)
    breite = breite_text + (luecke + QFontMetrics(klein).horizontalAdvance(zahl) if zahl else 0)
    x = {'mitte': (links + rechts - breite) // 2, 'rechts': rechts - breite}.get(st['position'], links)
    painter.drawText(QPoint(x, grundlinie), text)
    if zahl:
        blass = QColor(farbe)
        blass.setAlphaF(0.6)
        painter.setFont(klein)
        painter.setPen(blass)
        painter.drawText(QPoint(x + breite_text + luecke, grundlinie), zahl)
    # Die Linie beginnt immer an der Überschrift und läuft zum Rand, nach links also gespiegelt.
    mitte, luecke = grundlinie - fm.xHeight() // 2, luecke + 4
    if st['position'] != 'rechts':
        start = x + breite + luecke
        zeichne_linie(
            painter, st['linien_art'], start, mitte, (rechts - start) * st['linien_laenge'] // 100, st['linien_staerke'], linie)
    if st['position'] in ('mitte', 'rechts'):
        start = x - luecke
        painter.save()
        painter.translate(start, 0)
        painter.scale(-1, 1)
        zeichne_linie(
            painter, st['linien_art'], 0, mitte, (start - links) * st['linien_laenge'] // 100, st['linien_staerke'], linie)
        painter.restore()


def zeichne_linie(painter, art, x, mitte, breite, s, farbe):
    """Zeichnet eine Trennlinie der Stärke s, senkrecht um mitte zentriert."""
    if breite < 1 or s < 1:
        return
    oben, ende = mitte - s // 2, x + breite
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(farbe)
    if art in ('gepunktet', 'gestrichelt', 'strichpunkt'):
        strich, luecke = max(8, 5 * s), max(4, 3 * s)
        muster = {'gepunktet': (s,), 'gestrichelt': (strich,), 'strichpunkt': (strich, s)}[art]
        rund = s > 2  # kleinere Punkte bleiben als Quadrat schärfer
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, rund)
        i = 0
        while x + muster[i % len(muster)] <= ende:
            laenge = muster[i % len(muster)]
            if rund and laenge == s:
                painter.drawEllipse(QRect(x, oben, s, s))
            else:
                painter.drawRect(QRect(x, oben, laenge, s))
            x += laenge + luecke
            i += 1
    elif art == 'doppelt':
        luecke = max(2, s)
        oben = mitte - (2 * s + luecke) // 2
        painter.drawRect(QRect(x, oben, breite, s))
        painter.drawRect(QRect(x, oben + s + luecke, breite, s))
    elif art in ('auslaufend', 'beidseitig'):
        verlauf = QLinearGradient(x, 0, ende, 0)
        durchsichtig = QColor(farbe)
        durchsichtig.setAlpha(0)
        if art == 'beidseitig':
            verlauf.setColorAt(0, durchsichtig)
            verlauf.setColorAt(0.5, farbe)
        else:
            verlauf.setColorAt(0, farbe)
        verlauf.setColorAt(1, durchsichtig)
        painter.setBrush(QBrush(verlauf))
        painter.drawRect(QRect(x, oben, breite, s))
    elif art == 'welle':
        halbe, hub = 6 + 2 * s, 2 + s
        pfad = QPainterPath()
        pfad.moveTo(x, mitte)
        # bündig abschneiden, sonst ragt die Welle bei dicken Linien über
        painter.setClipRect(QRect(x, mitte - 8 * s - 8, breite, 16 * s + 16), Qt.ClipOperation.IntersectClip)
        while x < ende:
            pfad.quadTo(x + halbe / 2, mitte + 2 * hub, x + halbe, mitte)
            x, hub = x + halbe, -hub
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(farbe, s))
        painter.drawPath(pfad)
    else:
        painter.drawRect(QRect(x, oben, breite, s))
    painter.restore()


# Ersatzmethoden: bekommen zusätzlich die Anordnung a {{{
def visualRect(self, a, index):
    if not index.isValid() or index.row() >= a.anzahl:
        return QRect()
    return a.rechteck(index.row()).translated(0, -self.verticalScrollBar().value())


def indexAt(self, a, p):
    b = a.buch_bei(p.x(), p.y() + self.verticalScrollBar().value())
    return self.model().index(b, 0) if b > -1 else QModelIndex()


def horizontalOffset(self, a):
    return 0


def verticalOffset(self, a):
    return self.verticalScrollBar().value()


def updateGeometries(self, a):
    vsb, hoehe = self.verticalScrollBar(), self.viewport().height()
    vsb.setSingleStep(a.schritt_y)
    vsb.setPageStep(hoehe)
    vsb.setRange(0, max(0, a.hoehe - hoehe))
    self.horizontalScrollBar().setRange(0, 0)


def scrollContentsBy(self, a, dx, dy):
    self.viewport().update()


def scrollTo(self, a, index, hint=QAbstractItemView.ScrollHint.EnsureVisible):
    if not index.isValid() or index.row() >= a.anzahl:
        return
    updateGeometries(self, a)
    r = a.rechteck(index.row())
    H = QAbstractItemView.ScrollHint
    vsb, hoehe = self.verticalScrollBar(), self.viewport().height()
    oben = r.top() - a.abstand
    if any(g[2] + a.kopf_hoehe == r.top() for g in a.koepfe_in(r.adjusted(0, -a.kopf_hoehe, 0, 0))):
        oben = r.top() - a.kopf_hoehe  # erste Reihe einer Gruppe: Überschrift mit zeigen
    unten = r.bottom() + a.abstand - hoehe
    if hint == H.PositionAtTop:
        y = oben
    elif hint == H.PositionAtBottom:
        y = unten
    elif hint == H.PositionAtCenter:
        y = r.center().y() - hoehe // 2
    else:
        y = vsb.value()
        if y < unten:
            y = unten
        if y > oben:
            y = oben
    vsb.setValue(y)


def setSelection(self, a, rect, command):
    m, sel = self.model(), QItemSelection()
    start = vorher = None
    for b in a.buecher_in(rect.normalized().translated(0, self.verticalScrollBar().value())):
        if start is None:
            start = b
        elif b != vorher + 1:
            sel.select(m.index(start, 0), m.index(vorher, 0))
            start = b
        vorher = b
    if start is not None:
        sel.select(m.index(start, 0), m.index(vorher, 0))
    self.selectionModel().select(sel, command)


def visualRegionForSelection(self, a, selection):
    v = self.verticalScrollBar().value()
    ans = QRegion()
    for b in a.buecher_in(self.viewport().rect().translated(0, v)):
        if selection.contains(self.model().index(b, 0)):
            ans += QRegion(a.rechteck(b).translated(0, -v))
    return ans


def moveCursor(self, a, aktion, modifiers):
    C = QAbstractItemView.CursorAction
    aktion = C(aktion)
    if not a.anzahl:
        return QModelIndex()
    ci = self.currentIndex()
    if not ci.isValid():
        return self.model().index(0, 0)
    b = min(ci.row(), a.anzahl - 1)
    if aktion in (C.MoveLeft, C.MovePrevious):
        b -= 1
    elif aktion in (C.MoveRight, C.MoveNext):
        b += 1
    elif aktion == C.MoveHome:
        b = 0
    elif aktion == C.MoveEnd:
        b = a.anzahl - 1
    else:
        z = a.zeile_von(b)
        spalte = b - a.zeilen[z][1]
        weite = 1
        if aktion in (C.MovePageUp, C.MovePageDown):
            weite = max(1, self.viewport().height() // a.schritt_y)
        neu = z + (weite if aktion in (C.MoveDown, C.MovePageDown) else -weite)
        neu = max(0, min(neu, len(a.zeilen) - 1))
        if neu != z:
            _, erstes, n = a.zeilen[neu]
            b = erstes + min(spalte, n - 1)
    return self.model().index(max(0, min(b, a.anzahl - 1)), 0)


def number_of_columns(self, a):
    return a.spalten


def paintEvent(self, a, ev):
    d = self.delegate
    dpr = self.device_pixel_ratio
    d.cover_cache.set_thumbnail_size(int(dpr * d.cover_size.width()), int(dpr * d.cover_size.height()))
    m, sm, v = self.model(), self.selectionModel(), self.verticalScrollBar().value()
    S = QStyle.StateFlag
    maus = QModelIndex()
    if self.viewport().underMouse():
        maus = self.indexAt(self.viewport().mapFromGlobal(QCursor.pos()))
    aktuell = self.currentIndex()
    basis = QStyleOptionViewItem()
    self.initViewItemOption(basis)
    bereich = ev.rect().translated(0, v)
    with QPainter(self.viewport()) as painter:
        for gruppe in a.koepfe_in(bereich):
            zeichne_kopf(self, painter, a, gruppe, v)
        painter.setFont(self.font())
        for b in a.buecher_in(bereich):
            index = m.index(b, 0)
            option = QStyleOptionViewItem(basis)
            option.rect = a.rechteck(b).translated(0, -v)
            if sm is not None and sm.isSelected(index):
                option.state |= S.State_Selected
            if maus.isValid() and maus.row() == b:
                option.state |= S.State_MouseOver
            if aktuell.isValid() and aktuell.row() == b and self.hasFocus():
                option.state |= S.State_HasFocus
            painter.save()
            d.paint(painter, option, index)
            painter.restore()
# }}}


def patch_raster():
    def ersetze(name, neu):
        original = getattr(GridView, name)

        @wraps(neu)
        def methode(self, *args, **kw):
            a = anordnung(self)
            if a is None:
                return original(self, *args, **kw)
            return neu(self, a, *args, **kw)

        setattr(GridView, name, methode)

    for f in (
        visualRect, indexAt, horizontalOffset, verticalOffset, updateGeometries, scrollContentsBy, scrollTo,
        setSelection, visualRegionForSelection, moveCursor, number_of_columns, paintEvent,
    ):
        ersetze(f.__name__, f)

    def ersetze_property(name, neu):
        original = getattr(GridView, name)

        def wert(self):
            a = anordnung(self)
            if a is None:
                return original.fget(self)
            v = self.verticalScrollBar().value()
            sichtbar = list(a.buecher_in(self.viewport().rect().translated(0, v)))
            return neu(sichtbar) if sichtbar else None

        setattr(GridView, name, property(wert))

    ersetze_property('first_visible_row', lambda s: s[0])
    ersetze_property('last_visible_row', lambda s: s[-1] + 1)

    resize = GridView.resizeEvent

    @wraps(resize)
    def resizeEvent(self, ev):
        resize(self, ev)
        a = anordnung(self)
        if a is not None:
            updateGeometries(self, a)

    GridView.resizeEvent = resizeEvent


def einrichten():
    """Muss laufen, bevor Calibre das Raster erzeugt. Mehrfacher Aufruf schadet nicht."""
    if not getattr(GridView, '_rt_aktiv', False):
        GridView._rt_aktiv = True
        patch_sortierung()
        patch_raster()


def setze_modus(neu):
    global modus
    modus = neu


def setze_stil(neu):
    global stil
    stil = dict(neu)


def neu_zeichnen(raster):
    """Geänderten Stil übernehmen, ohne neu zu sortieren."""
    raster.updateGeometries()
    raster.viewport().update()
