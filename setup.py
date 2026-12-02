#!/usr/bin/env python3
"""Seed only missing files. Existing local state is never overwritten."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
indexers = ROOT / 'state/jackett/Jackett/Indexers'
plugins = ROOT / 'state/lampa-client/plugins'
for path in (indexers, plugins, ROOT/'state/database', ROOT/'state/torrserver'):
    path.mkdir(parents=True, exist_ok=True)
for source, dest in [(x, indexers/x.name) for x in (ROOT/'templates/indexers').glob('*.json')] + [(ROOT/'plugins/studios.js', plugins/'studios.js')]:
    if dest.exists():
        print('Сохранён существующий:', dest.relative_to(ROOT))
    else:
        shutil.copyfile(source, dest)
        print('Создан:', dest.relative_to(ROOT))
print('Готово. Учётные данные добавляются в интерфейсе Jackett.')
