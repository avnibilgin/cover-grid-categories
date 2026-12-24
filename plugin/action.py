from functools import partial

from qt.core import QActionGroup, QApplication, QMenu, QTimer, QToolButton

from calibre.gui2.actions import InterfaceAction

from calibre_plugins.raster_trenner import raster
from calibre_plugins.raster_trenner.einstellungen import lade_stil, prefs
from calibre_plugins.raster_trenner.gruppen import MODI


class RasterTrennerAction(InterfaceAction):
    name = 'Raster-Trenner'
    action_spec = ('Gruppieren', 'sort.png', 'Bücher im Titelbildraster nach Gattung, Autor oder Status trennen', None)
    action_type = 'current'
    popup_type = QToolButton.ToolButtonPopupMode.InstantPopup
    dont_add_to = frozenset({'context-menu-device', 'toolbar-device', 'menubar-device'})

    def __init__(self, parent, site_customization):
        super().__init__(parent, site_customization)
        # Hier gibt es das Raster noch nicht, die Erweiterung greift also von Anfang an.
        modus = prefs['modus']
        raster.setze_modus(modus if modus in dict(MODI) else '')
        raster.setze_stil(lade_stil())
        raster.einrichten()

    def genesis(self):
        self.menu = QMenu(self.gui)
        self.auswahl = QActionGroup(self.menu)
        for modus, name in MODI:
            ac = self.menu.addAction(name)
            ac.setCheckable(True)
            ac.setChecked(modus == raster.modus)
            ac.triggered.connect(partial(self.umschalten, modus))
            self.auswahl.addAction(ac)
            if not modus:
                self.menu.addSeparator()
        self.menu.addSeparator()
        self.menu.addAction('Aussehen anpassen …').triggered.connect(self.einstellen)
        self.qaction.setMenu(self.menu)
        self.pruef_timer = QTimer(self)
        self.pruef_timer.setSingleShot(True)
        self.pruef_timer.setInterval(300)
        self.pruef_timer.timeout.connect(self.neu_einordnen)

    def initialization_complete(self):
        m = self.gui.library_view.model()
        m.dataChanged.connect(self.pruefen)
        m.rowsInserted.connect(self.pruefen)

    def umschalten(self, modus, *args):
        if modus == raster.modus:
            return
        prefs['modus'] = modus
        raster.setze_modus(modus)
        self.gui.library_view.resort()

    def einstellen(self, *args):
        from calibre_plugins.raster_trenner.dialog import zeige_dialog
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
        if raster.modus and db is not None and raster.ist_veraltet(db.data):
            view.resort()
