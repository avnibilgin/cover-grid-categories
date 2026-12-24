# Cover Grid Categories

**English** | [Deutsch](README.de.md)

A calibre plugin that divides the cover grid into groups. Each group gets a heading with the number of books and a divider line.

![Cover grid grouped by tags](bilder/group-by-tags.jpg)

## Features

- **Group by** tags, author (A–Z), series, rating, language, publisher, date and custom columns
- **Works without any setup:** the plugin finds suitable columns and all tags in your library by itself.
- **One group per book:** if a book has several tags, the rarest one is used at first, because it is usually more specific, for example “Crime” rather than “Novel”.
- **Your choice:** uncheck fields and values, drag values to reorder them
- **Appearance:** font and position of the heading, eight line styles, colors and spacing, with a live preview
- Your own sort order still applies within each group. With “Authors (A–Z)” books are always sorted by author, series are sorted by number.
- Books move to their new group by themselves when you edit them.

## Installation

1. Download `Cover-Grid-Categories.zip` from [Releases](https://github.com/avnibilgin/cover-grid-categories/releases/latest).
2. In calibre, go to **Preferences → Plugins → Load plugin from file** and select the ZIP file.
3. Add the **Group by** button to the main toolbar and restart calibre.

To update, load the new ZIP file the same way. Your settings are kept.

**Updating from version 0.8 or older:** the plugin was called “Raster-Trenner” back then. Remove it under **Preferences → Plugins** first, then load the new ZIP file and restart calibre. Your settings are copied.

## Usage

Choose a grouping from the **Group by** button in the toolbar. **Group by → Settings…** has two tabs:

- **Groups:** on the left, choose which fields appear in the menu. On the right, choose which values count and in which order. If a book has several values, the topmost checked one is used. New values are added at the end of your own order. **Order automatically** restores the default.
- **Appearance:** font, divider line and spacing.

![Line styles](bilder/line-styles.png)

The choice of groups is stored in each library, the appearance applies to all libraries.

## Good to know

- Requires calibre 9. Tested with 9.21 on Linux.
- calibre's program files are not changed. The plugin extends the cover grid in memory only, so larger calibre updates may require adjustments.
- Available in English and German. The plugin follows the language of calibre.
- More languages are welcome: copy `plugin/translations/de.po` and translate it.
- `python3 packen.py` builds the ZIP file from the `plugin` folder and needs `msgfmt` (GNU gettext).

## License

[GPL v3](LICENSE), like calibre itself.

The screenshot shows public domain classics with covers from [Standard Ebooks](https://standardebooks.org). The book look is calibre's own option “Draw covers like physical books”.
