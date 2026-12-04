"""Fetch Helsinki temperature forecast from FMI WFS into temperature.json."""
import datetime as dt
import json
import math
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = 'https://opendata.fmi.fi/wfs'
params = {
    'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature',
    'storedquery_id': 'fmi::forecast::harmonie::surface::point::timevaluepair',
    'place': 'helsinki', 'parameters': 'temperature', 'timestep': '60',
}
url = BASE + '?' + urllib.parse.urlencode(params)
request = urllib.request.Request(url, headers={'User-Agent': 'TuuliJaSahko/1.0', 'Accept': 'application/xml'})
with urllib.request.urlopen(request, timeout=60) as response:
    xml = response.read()
root = ET.fromstring(xml)
ns = '{http://www.opengis.net/waterml/2.0}'
rows = []
for item in root.iter(ns + 'MeasurementTVP'):
    time_node = item.find(ns + 'time')
    value_node = item.find(ns + 'value')
    if time_node is None or value_node is None or not time_node.text or not value_node.text:
        continue
    try:
        value = float(value_node.text)
        when = dt.datetime.fromisoformat(time_node.text.strip().replace('Z', '+00:00'))
    except ValueError:
        continue
    if math.isfinite(value):
        rows.append({'time': when.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z'), 'temperature': value})
rows = sorted({r['time']: r for r in rows}.values(), key=lambda r: r['time'])
if not rows:
    raise RuntimeError('FMI:n WFS ei palauttanut lämpötilapisteitä. Vanhaa temperature.json-tiedostoa ei korvata.')
output = {'source': 'Ilmatieteen laitos (FMI), HARMONIE', 'place': 'Helsinki', 'updated': dt.datetime.now(dt.timezone.utc).isoformat(), 'temperatures': rows}
Path('temperature.json').write_text(json.dumps(output, ensure_ascii=False), encoding='utf-8')
print('Lämpötilapisteitä:', len(rows), 'viimeinen:', rows[-1]['time'])
