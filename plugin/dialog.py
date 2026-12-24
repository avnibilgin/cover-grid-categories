"""Einstellungsdialog mit den Reitern Aussehen und Gruppen."""
from qt.core import (
    QAbstractItemView, QCheckBox, QColor, QComboBox, QDialog, QDialogButtonBox, QFont, QFontComboBox, QFormLayout,
    QGroupBox, QHBoxLayout, QIcon, QLabel, QListWidget, QListWidgetItem, QPainter, QPalette, QPixmap, QPushButton,
    QSize, QSizePolicy, QSpinBox, Qt, QTabWidget, QVBoxLayout, QWidget,
)

from calibre.gui2.ui import get_gui
from calibre.gui2.widgets2 import ColorButton

from calibre_plugins.cover_grid_categories import raster
from calibre_plugins.cover_grid_categories.einstellungen import speichere_stil
from calibre_plugins.cover_grid_categories.gruppen import (
    ANFANGS_VERSTECKT, BEREICH, felder, hat_werteliste, werteliste,
)
from calibre_plugins.cover_grid_categories.werte import LINIENARTEN, STIL

try:
    load_translations()  # stellt Calibre bereit, Texte in translations/
except NameError:
    pass


class Vorschau(QWidget):
    """Eine Überschrift auf dem echten Hintergrund des Rasters."""

    def __init__(self, parent):
        super().__init__(parent)
        self.st = dict(raster.stil)
        self.setMinimumSize(520, 110)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAccessibleName(_('Preview'))

    def zeige(self, st):
        self.st = st
        schrift = raster.kopf_schrift(get_gui().grid_view.font(), st)
        self.setFixedHeight(max(110, min(240, raster.kopf_hoehe(schrift, st) + 24)))
        self.update()

    def paintEvent(self, ev):
        g = get_gui().grid_view
        with QPainter(self) as p:
            p.fillRect(self.rect(), g.palette().color(QPalette.ColorRole.Base))
            if g._texture_pixmap is not None:
                p.drawTiledPixmap(self.rect(), g._texture_pixmap)
            raster.zeichne_ueberschrift(g, p, self.st, 20, self.width() - 20, 6, _('Science Fiction'), 17)


class Aussehen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        aussen = QVBoxLayout(self)
        self.vorschau = Vorschau(self)
        aussen.addWidget(self.vorschau)

        f = self.gruppe(_('Font'))
        self.eigene_schrift = QCheckBox(_('Custom font:'))
        self.schriftart = QFontComboBox()
        self.schriftart.setAccessibleName(_('Font family'))
        self.eigene_schrift.toggled.connect(self.schriftart.setEnabled)
        f.addRow(self.eigene_schrift, self.schriftart)
        self.schrift_prozent = self.zahl(80, 400, ' %', 5)
        f.addRow(_('&Size:'), self.schrift_prozent)
        self.schrift_staerke = QComboBox()
        for name, wert in ((_('Normal'), 400), (_('Semi-bold'), 600), (_('Bold'), 700)):
            self.schrift_staerke.addItem(name, wert)
        f.addRow(_('&Weight:'), self.schrift_staerke)
        self.schrift_kursiv = QCheckBox(_('&Italic'))
        f.addRow('', self.schrift_kursiv)
        self.schriftfarbart, self.schriftfarbe = self.farbwahl(
            f, _('&Color:'), ((_('Automatic'), 'auto'), (_('Custom color'), 'eigene')))
        self.position = QComboBox()
        for name, wert in ((_('Left'), 'links'), (_('Center'), 'mitte'), (_('Right'), 'rechts')):
            self.position.addItem(name, wert)
        f.addRow(_('&Position:'), self.position)
        self.anzahl_zeigen = QCheckBox(_('Show &number of books'))
        f.addRow('', self.anzahl_zeigen)

        f = self.gruppe(_('Divider line'))
        self.linien_art = QComboBox()
        self.linien_art.setIconSize(QSize(72, 16))
        for name, art in LINIENARTEN:
            self.linien_art.addItem(self.linien_bild(art), name, art)
        f.addRow(_('St&yle:'), self.linien_art)
        self.linien_farbart, self.linien_farbe = self.farbwahl(
            f, _('Co&lor:'), ((_('Same as font'), 'schrift'), (_('Custom color'), 'eigene')))
        self.linien_staerke = self.zahl(0, 12, ' px')
        self.linien_staerke.setSpecialValueText(_('No line'))
        f.addRow(_('&Thickness:'), self.linien_staerke)
        self.linien_laenge = self.zahl(5, 100, ' %', 5)
        f.addRow(_('L&ength:'), self.linien_laenge)
        self.linien_deckkraft = self.zahl(5, 100, ' %', 5)
        f.addRow(_('&Opacity:'), self.linien_deckkraft)

        f = self.gruppe(_('Spacing'))
        self.abstand_oben = self.zahl(0, 100, ' px')
        f.addRow(_('&Above the heading:'), self.abstand_oben)
        self.abstand_unten = self.zahl(0, 100, ' px')
        f.addRow(_('&Below the heading:'), self.abstand_unten)

        self.setze(raster.stil)
        for w in (self.eigene_schrift, self.schrift_kursiv, self.anzahl_zeigen):
            w.toggled.connect(self.geaendert)
        for w in (self.schrift_staerke, self.schriftfarbart, self.position, self.linien_art, self.linien_farbart):
            w.currentIndexChanged.connect(self.geaendert)
        for w in (self.schrift_prozent, self.linien_staerke, self.linien_laenge, self.linien_deckkraft,
                  self.abstand_oben, self.abstand_unten):
            w.valueChanged.connect(self.geaendert)
        for w in (self.schriftfarbe, self.linien_farbe):
            w.color_changed.connect(self.geaendert)
        self.schriftart.currentFontChanged.connect(self.geaendert)

    def gruppe(self, titel):
        g = QGroupBox(titel, self)
        self.layout().addWidget(g)
        return QFormLayout(g)

    def linien_bild(self, art):
        dpr = self.devicePixelRatioF()
        pm = QPixmap(int(72 * dpr), int(16 * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(Qt.GlobalColor.transparent)
        with QPainter(pm) as p:
            raster.zeichne_linie(p, art, 0, 8, 72, 1, self.palette().color(QPalette.ColorRole.Text))
        return QIcon(pm)

    def zahl(self, kleinste, groesste, einheit, schritt=1):
        s = QSpinBox(self)
        s.setRange(kleinste, groesste)
        s.setSingleStep(schritt)
        s.setSuffix(einheit)
        return s

    def farbwahl(self, form, titel, arten):
        art = QComboBox(self)
        for name, wert in arten:
            art.addItem(name, wert)
        knopf = ColorButton(parent=self)
        art.currentIndexChanged.connect(lambda *a: knopf.setVisible(art.currentData() == 'eigene'))
        zeile = QHBoxLayout()
        zeile.addWidget(art, 1)
        zeile.addWidget(knopf)
        form.addRow(titel, zeile)
        form.labelForField(zeile).setBuddy(art)
        return art, knopf

    def setze(self, st):
        def waehle(box, wert):
            box.setCurrentIndex(max(0, box.findData(wert)))
        g = get_gui().grid_view
        self.eigene_schrift.setChecked(bool(st['schriftart']))
        self.schriftart.setEnabled(bool(st['schriftart']))
        self.schriftart.setCurrentFont(QFont(st['schriftart'] or g.font().family()))
        waehle(self.schrift_staerke, st['schrift_staerke'])
        waehle(self.schriftfarbart, 'eigene' if st['schriftfarbe'] else 'auto')
        self.schriftfarbe.color = st['schriftfarbe'] or g.palette().color(QPalette.ColorRole.Text).name()
        waehle(self.position, st['position'])
        waehle(self.linien_art, st['linien_art'])
        waehle(self.linien_farbart, st['linien_farbart'])
        self.linien_farbe.color = st['linien_farbe']
        self.schriftfarbe.setVisible(self.schriftfarbart.currentData() == 'eigene')
        self.linien_farbe.setVisible(self.linien_farbart.currentData() == 'eigene')
        for k in ('schrift_kursiv', 'anzahl_zeigen'):
            getattr(self, k).setChecked(st[k])
        for k in ('schrift_prozent', 'linien_staerke', 'linien_laenge', 'linien_deckkraft', 'abstand_oben', 'abstand_unten'):
            getattr(self, k).setValue(st[k])
        self.geaendert()

    def stil(self):
        def farbe(knopf, ersatz):
            c = QColor(knopf.color or '')
            return c.name() if c.isValid() else ersatz
        st = {
            'schriftart': self.schriftart.currentFont().family() if self.eigene_schrift.isChecked() else '',
            'schrift_staerke': self.schrift_staerke.currentData(),
            'schriftfarbe': farbe(self.schriftfarbe, '') if self.schriftfarbart.currentData() == 'eigene' else '',
            'position': self.position.currentData(),
            'linien_art': self.linien_art.currentData(),
            'linien_farbart': self.linien_farbart.currentData(),
            'linien_farbe': farbe(self.linien_farbe, STIL['linien_farbe']),
        }
        for k in ('schrift_kursiv', 'anzahl_zeigen'):
            st[k] = getattr(self, k).isChecked()
        for k in ('schrift_prozent', 'linien_staerke', 'linien_laenge', 'linien_deckkraft', 'abstand_oben', 'abstand_unten'):
            st[k] = getattr(self, k).value()
        return st

    def geaendert(self, *args):
        self.vorschau.zeige(self.stil())

    def zuruecksetzen(self):
        self.setze(STIL)

    def speichern(self):
        st = self.stil()
        speichere_stil(st)
        raster.setze_stil(st)
        raster.neu_zeichnen(get_gui().grid_view)


class Gruppen(QWidget):
    """Welche Felder im Menü stehen und welche Werte in welcher Reihenfolge gelten."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cache = get_gui().current_db.new_api
        self.felder = felder(self.cache)
        self.wahl = {k: dict(v) for k, v in self.cache.pref('werte', {}, namespace=BEREICH).items()}
        self.fuellt = False
        quer = QHBoxLayout(self)

        g = QGroupBox(_('Show in the “Group by” menu'), self)
        quer.addWidget(g, 2)
        l = QVBoxLayout(g)
        self.menue = QListWidget(g)
        self.menue.setAccessibleName(_('Fields in the menu'))
        l.addWidget(self.menue)
        gespeichert = self.cache.pref('menue', {}, namespace=BEREICH)
        for f, name in self.felder.items():
            self.zeile(self.menue, name, f, gespeichert.get(f, f not in ANFANGS_VERSTECKT))

        g = QGroupBox(_('Values and order'), self)
        quer.addWidget(g, 3)
        l = QVBoxLayout(g)
        self.feld = QComboBox(g)
        self.feld.setAccessibleName(_('Field'))
        for f, name in self.felder.items():
            if hat_werteliste(self.cache, f):
                self.feld.addItem(name, f)
        l.addWidget(self.feld)
        self.werte = QListWidget(g)
        self.werte.setAccessibleName(_('Values'))
        self.werte.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.werte.setDefaultDropAction(Qt.DropAction.MoveAction)
        l.addWidget(self.werte)
        hinweis = QLabel(_('Drag to reorder. If a book has several values, the topmost checked one is used.'), g)
        hinweis.setWordWrap(True)
        l.addWidget(hinweis)
        z = QHBoxLayout()
        l.addLayout(z)
        self.hoch, self.runter = QPushButton(_('Move &up')), QPushButton(_('Move &down'))
        self.auto = QPushButton(_('Order auto&matically'))
        self.auto.setToolTip(_('Rare tags first, because they are usually more specific'))
        for k in (self.hoch, self.runter, self.auto):
            z.addWidget(k)
        z.addStretch(1)
        self.hoch.clicked.connect(lambda: self.verschiebe(-1))
        self.runter.clicked.connect(lambda: self.verschiebe(1))
        self.auto.clicked.connect(self.automatisch)

        self.feld.currentIndexChanged.connect(self.zeige_werte)
        self.werte.itemChanged.connect(self.haken_geaendert)
        # Je nach Qt-Version meldet das Ziehen ein Verschieben oder Einfügen und Entfernen.
        for signal in (self.werte.model().rowsMoved, self.werte.model().rowsInserted, self.werte.model().rowsRemoved):
            signal.connect(self.folge_geaendert)
        aktiv = self.feld.findData(raster.modus)
        self.feld.setCurrentIndex(max(0, aktiv))
        self.zeige_werte()

    def zeile(self, liste, text, wert, an):
        i = QListWidgetItem(text)
        i.setData(Qt.ItemDataRole.UserRole, wert)
        i.setFlags((i.flags() | Qt.ItemFlag.ItemIsUserCheckable) & ~Qt.ItemFlag.ItemIsDropEnabled)
        i.setCheckState(Qt.CheckState.Checked if an else Qt.CheckState.Unchecked)
        liste.addItem(i)

    def zeilen(self, liste):
        for n in range(liste.count()):
            i = liste.item(n)
            yield i.data(Qt.ItemDataRole.UserRole), i.checkState() == Qt.CheckState.Checked

    def zeige_werte(self, *args):
        self.fuellt = True
        self.werte.clear()
        f = self.feld.currentData()
        if f:
            for wert, anzahl, an in werteliste(self.cache, f, self.wahl.get(f, {})):
                self.zeile(self.werte, f'{wert}  ({anzahl})', wert, an)
        self.fuellt = False

    def haken_geaendert(self, *args):
        if not self.fuellt:
            self.wahl.setdefault(self.feld.currentData(), {})['aus'] = [w for w, an in self.zeilen(self.werte) if not an]

    def folge_geaendert(self, *args):
        if not self.fuellt:
            self.wahl.setdefault(self.feld.currentData(), {})['folge'] = [w for w, an in self.zeilen(self.werte)]

    def verschiebe(self, um):
        n = self.werte.currentRow()
        if n < 0 or not 0 <= n + um < self.werte.count():
            return
        self.fuellt = True
        self.werte.insertItem(n + um, self.werte.takeItem(n))
        self.werte.setCurrentRow(n + um)
        self.fuellt = False
        self.folge_geaendert()

    def automatisch(self):
        self.wahl.get(self.feld.currentData(), {}).pop('folge', None)
        self.zeige_werte()

    def zuruecksetzen(self):
        self.wahl = {}
        self.zeige_werte()
        for n in range(self.menue.count()):
            i = self.menue.item(n)
            an = i.data(Qt.ItemDataRole.UserRole) not in ANFANGS_VERSTECKT
            i.setCheckState(Qt.CheckState.Checked if an else Qt.CheckState.Unchecked)

    def speichern(self):
        """True, wenn neu gruppiert werden muss."""
        # Nur Abweichungen speichern, damit neue Spalten von selbst erscheinen
        menue = {f: an for f, an in self.zeilen(self.menue) if an != (f not in ANFANGS_VERSTECKT)}
        if menue != self.cache.pref('menue', {}, namespace=BEREICH):
            self.cache.set_pref('menue', menue, namespace=BEREICH)
        werte = {f: w for f, w in ((f, {k: v for k, v in w.items() if v}) for f, w in self.wahl.items()) if w}
        if werte == self.cache.pref('werte', {}, namespace=BEREICH):
            return False
        self.cache.set_pref('werte', werte, namespace=BEREICH)
        return True


class Einstellungen(QTabWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.gruppen = Gruppen(self)
        self.aussehen = Aussehen(self)
        self.addTab(self.gruppen, _('Groups'))
        self.addTab(self.aussehen, _('Appearance'))

    def zuruecksetzen(self):
        self.currentWidget().zuruecksetzen()

    def speichern(self):
        self.aussehen.speichern()
        if self.gruppen.speichern():
            get_gui().iactions['Cover Grid Categories'].neu_gruppieren()


class Dialog(QDialog):
    def __init__(self, gui):
        super().__init__(gui)
        self.setWindowTitle(_('Cover Grid Categories: Settings'))
        l = QVBoxLayout(self)
        self.w = Einstellungen(self)
        l.addWidget(self.w)
        B = QDialogButtonBox.StandardButton
        self.knoepfe = QDialogButtonBox(B.Ok | B.Cancel | B.Apply | B.RestoreDefaults, Qt.Orientation.Horizontal, self)
        self.knoepfe.button(B.RestoreDefaults).setText(_('Reset this tab'))
        self.knoepfe.button(B.RestoreDefaults).clicked.connect(self.w.zuruecksetzen)
        self.knoepfe.button(B.Apply).clicked.connect(self.w.speichern)
        self.knoepfe.accepted.connect(self.accept)
        self.knoepfe.rejected.connect(self.reject)
        l.addWidget(self.knoepfe)

    def accept(self):
        self.w.speichern()
        super().accept()


def zeige_dialog(gui):
    Dialog(gui).exec()
