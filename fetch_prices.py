"""Hae pörssisähkön hinnat GitHub Actionsissa, ei selaimessa."""
import json
import urllib.request
from pathlib import Path

url = 'https://porssisahkon.fi/api/v1/prices'
req = urllib.request.Request(url, headers={'User-Agent': 'TuuliJaSahko/1.0 (GitHub Actions)', 'Accept': 'application/json'})
with urllib.request.urlopen(req, timeout=30) as r:
    data = json.load(r)
if not isinstance(data, dict) or not isinstance(data.get('prices'), list) or not data['prices']:
    raise RuntimeError('Hintarajapinta ei palauttanut kelvollisia hintoja; vanhaa tiedostoa ei korvata.')
Path('prices.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
print('Hintajaksoja:', len(data['prices']))
