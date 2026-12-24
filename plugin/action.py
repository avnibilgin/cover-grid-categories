from functools import partial

from qt.core import QActionGroup, QApplication, QMenu, QTimer, QToolButton

from calibre.gui2 import info_dialog
from calibre.gui2.actions import InterfaceAction

from calibre_plugins.cover_grid_categories import raster, umstieg
from calibre_plugins.cover_grid_categories.einstellungen import lade_stil, prefs
from calibre_plugins.cover_grid_categories.gruppen import felder, menue_felder

try:
    load_translations()  # stellt Calibre bereit, Texte in translations/
except NameError:
    pass


class CoverGridCategoriesAction(InterfaceAction):
    name = 'Cover Grid Categories'
    action_spec = (_('Group by'), 'sort.png', _('Divide the cover grid into groups with headings'), None)
    action_type = 'current'
    popup_type = QToolButton.ToolButtonPopupMode.InstantPopup
    dont_add_to = frozenset({'context-menu-device', 'toolbar-device', 'menubar-device'})

    def __init__(self, parent, site_customization):
        super().__init__(parent, site_customization)
        # Zusammen mit dem Vorgänger würden beide das Raster verändern.
        self.ruht = umstieg.altes_plugin_aktiv()
        if self.ruht:
            return
        umstieg.einstellungen_uebernehmen()
        # Hier gibt es das Raster noch nicht, die Erweiterung greift also von Anfang an.
        umstieg.modus_umstellen()
        raster.setze_modus(prefs['modus'])
        raster.setze_stil(lade_stil())
        raster.einrichten()

    def genesis(self):
        self.menu = QMenu(self.gui)
        # Beim Öffnen aufbauen: Bibliothek oder Spalten können sich geändert haben.
        self.menu.aboutToShow.connect(self.menue_aufbauen)
        self.menu.addAction(_('Settings…')).triggered.connect(self.einstellen)
        self.qaction.setMenu(self.menu)
        self.pruef_timer = QTimer(self)
        self.pruef_timer.setSingleShot(True)
        self.pruef_timer.setInterval(300)
        self.pruef_timer.timeout.connect(self.neu_einordnen)

    def initialization_complete(self):
        if self.ruht:
            self.qaction.setEnabled(False)
            QTimer.singleShot(0, self.vorgaenger_melden)
            return
        m = self.gui.library_view.model()
        m.dataChanged.connect(self.pruefen)
        m.rowsInserted.connect(self.pruefen)
        if umstieg.bibliothek_umstellen(self.gui.current_db.new_api):
            self.neu_gruppieren()
        self.menue_aufbauen()

    def library_changed(self, db):
        self.menue_aufbauen()

    def vorgaenger_melden(self):
        info_dialog(self.gui, self.name, _(
            'This plugin replaces “Raster-Trenner”. Please remove “Raster-Trenner” under Preferences → Plugins '
            'and restart calibre. Your settings will be copied.'), show=True)

    def menue_aufbauen(self):
        if self.ruht:
            return
        cache = self.gui.current_db.new_api
        alle, eintraege = felder(cache), menue_felder(cache)
        aktiv = raster.modus if raster.modus in alle else ''
        if aktiv:
            eintraege.setdefault(aktiv, alle[aktiv])
        self.menu.clear()
        self.auswahl = QActionGroup(self.menu)
        for modus, name in [('', _('No grouping')), *eintraege.items()]:
            ac = self.menu.addAction(name.replace('&', '&&'))
            ac.setCheckable(True)
            ac.setChecked(modus == aktiv)
            ac.triggered.connect(partial(self.umschalten, modus))
            self.auswahl.addAction(ac)
            if not modus:
                self.menu.addSeparator()
        self.menu.addSeparator()
        self.menu.addAction(_('Settings…')).triggered.connect(self.einstellen)

    def umschalten(self, modus, *args):
        if modus == raster.modus:
            return
        prefs['modus'] = modus
        raster.setze_modus(modus)
        self.gui.library_view.resort()

    def neu_gruppieren(self):
        """Nach geänderter Auswahl oder Reihenfolge der Werte."""
        if raster.modus:
            raster.vergiss_gruppen(self.gui.current_db.data)
            self.gui.library_view.resort()

    def einstellen(self, *args):
        from calibre_plugins.cover_grid_categories.dialog import zeige_dialog
        zeige_dialog(self.gui)

    def pruefen(self, *args):
        if raster.modus:
            self.pruef_timer.start()

    def neu_einordnen(self):
        """Nach geänderten Metadaten ein Buch in seine neue Gruppe verschieben."""
        if QApplication.activeModalWidget() is not None:
            # Der Metadaten-Dialog merkt sich Zeilennummern, deshalb erst danach umsortieren.
            self.pruef_timer.start()
            return
        view = self.gui.library_view
        db = view.model().db
        if db is not None and raster.ist_veraltet(db.data):
            view.resort()
