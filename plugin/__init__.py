from calibre.customize import InterfaceActionBase


class RasterTrennerPlugin(InterfaceActionBase):
    name = 'Raster-Trenner'
    description = 'Gruppiert das Titelbildraster mit Überschriften und Trennlinien, z. B. nach Schlagwort, Autor oder eigener Spalte'
    supported_platforms = ['linux', 'osx', 'windows']
    author = 'Avni Bilgin'
    version = (0, 7, 0)
    minimum_calibre_version = (9, 0, 0)
    actual_plugin = 'calibre_plugins.raster_trenner.action:RasterTrennerAction'

    def is_customizable(self):
        return True

    def config_widget(self):
        from calibre_plugins.raster_trenner.dialog import Einstellungen
        return Einstellungen()

    def save_settings(self, config_widget):
        config_widget.speichern()
