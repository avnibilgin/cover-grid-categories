from calibre.customize import InterfaceActionBase

try:
    load_translations()  # stellt Calibre bereit, Texte in translations/
except NameError:
    pass


class RasterTrennerPlugin(InterfaceActionBase):
    name = 'Raster-Trenner'
    description = _('Group the cover grid by tags, author, series or custom columns, with headings and divider lines')
    supported_platforms = ['linux', 'osx', 'windows']
    author = 'Avni Bilgin'
    version = (0, 8, 0)
    minimum_calibre_version = (9, 0, 0)
    actual_plugin = 'calibre_plugins.raster_trenner.action:RasterTrennerAction'

    def is_customizable(self):
        return True

    def config_widget(self):
        from calibre_plugins.raster_trenner.dialog import Einstellungen
        return Einstellungen()

    def save_settings(self, config_widget):
        config_widget.speichern()
