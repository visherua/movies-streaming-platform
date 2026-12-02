#!/usr/bin/env python3
"""Add a local Jackett Torznab feed without printing its API key."""
import json, os, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ip = os.environ.get('LAMPAC_BIND_IP', '')
if not ip and (ROOT/'.env').exists():
    for line in (ROOT/'.env').read_text(encoding='utf-8-sig').splitlines():
        if line.strip().startswith('LAMPAC_BIND_IP='):
            ip = line.strip().split('=', 1)[1].strip().strip('"\'')
if not ip or ip == '0.0.0.0':
    sys.exit('Укажи конкретный локальный IP в .env')
config_path = ROOT/'state/jackett/Jackett/ServerConfig.json'
try:
    config = json.loads(config_path.read_text(encoding='utf-8-sig'))
    api_key = config.get('APIKey')
    if not isinstance(api_key, str) or not api_key:
        sys.exit('Ключ Jackett ещё не создан: запусти Jackett и проверь его панель')
    url = f'http://{ip}:9118/ts/settings'
    def post(obj):
        req = urllib.request.Request(url, data=json.dumps(obj).encode(), headers={'Content-Type':'application/json'}, method='POST')
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
            return json.loads(data) if data.strip() else None
    sets = post({'action':'get'})
    if not isinstance(sets, dict) or 'TorznabUrls' not in sets or 'EnableTorznabSearch' not in sets:
        sys.exit('Формат настроек TorrServer не распознан; настройки не менялись')
    feeds = sets['TorznabUrls'] or []
    if not isinstance(feeds, list):
        sys.exit('Формат списка Torznab не распознан; настройки не менялись')
    if feeds:
        sys.exit('В TorrServer уже есть Torznab-канал: настройки не менялись. Проверь его вручную.')
    sets['TorznabUrls'] = [{'Name':'Jackett','Host':'http://jackett:9117/api/v2.0/indexers/all/results/torznab/api','Key':api_key,'Categories':'','CatType':'all'}]
    sets['EnableTorznabSearch'] = True
    post({'action':'set','sets':sets})
    after = post({'action':'get'})
    found = any(x.get('Host') == sets['TorznabUrls'][0]['Host'] and x.get('CatType') == 'all' and x.get('Key') == api_key for x in (after.get('TorznabUrls') or []))
    if not found or not after.get('EnableTorznabSearch'):
        sys.exit('Настройки отправлены, но проверка не прошла; проверь TorrServer вручную')
    print('Torznab настроен: Jackett, категории all. API-ключ скрыт.')
except (OSError, ValueError, urllib.error.URLError) as exc:
    sys.exit(f'Не удалось получить или применить настройки: {type(exc).__name__}. Проверь, что сервисы запущены.')
