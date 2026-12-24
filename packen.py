#!/usr/bin/env python3
"""Packt den Ordner plugin/ zu Cover-Grid-Categories.zip, das Calibre laden kann.

Übersetzungen (.po) werden dabei geprüft und übersetzt. Dafür muss msgfmt aus GNU gettext installiert sein.
"""
import ast
import gettext
import io
import subprocess
import sys
import zipfile
from pathlib import Path

hier = Path(__file__).resolve().parent
plugin = hier / 'plugin'
ziel = hier / 'Cover-Grid-Categories.zip'


def texte_im_code():
    for datei in plugin.glob('*.py'):
        for n in ast.walk(ast.parse(datei.read_text('utf-8'))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == '_':
                yield n.args[0].value


texte = set(texte_im_code())
with zipfile.ZipFile(ziel, 'w', zipfile.ZIP_DEFLATED) as z:
    for datei in sorted(plugin.iterdir()):
        if datei.suffix in ('.py', '.txt'):
            z.write(datei, datei.name)
    for po in sorted((plugin / 'translations').glob('*.po')):
        mo = subprocess.run(['msgfmt', '--check', '-o', '-', po], check=True, capture_output=True).stdout
        katalog = {k for k in gettext.GNUTranslations(io.BytesIO(mo))._catalog if k}
        if katalog != texte:
            sys.exit(f'{po.name}: fehlt {sorted(texte - katalog)}, überflüssig {sorted(katalog - texte)}')
        z.writestr(f'translations/{po.stem}.mo', mo)
print(ziel)
