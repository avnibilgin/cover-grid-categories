#!/usr/bin/env python3
"""Packt den Ordner plugin/ zu Raster-Trenner.zip, das Calibre laden kann."""
import zipfile
from pathlib import Path

hier = Path(__file__).resolve().parent
ziel = hier / 'Raster-Trenner.zip'
with zipfile.ZipFile(ziel, 'w', zipfile.ZIP_DEFLATED) as z:
    for datei in sorted((hier / 'plugin').iterdir()):
        if datei.suffix in ('.py', '.txt'):
            z.write(datei, datei.name)
print(ziel)
