"""Hae Fingridin tuulivoiman toteuma ja 72 h ennuste wind.json-tiedostoon."""
import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

key=os.environ.get('FINGRID_API_KEY')
if not key:
    raise SystemExit('FINGRID_API_KEY puuttuu GitHub Secrets -asetuksista.')
now=dt.datetime.now(dt.timezone.utc)
start=(now-dt.timedelta(hours=26)).isoformat(timespec='seconds').replace('+00:00','Z')
end=(now+dt.timedelta(hours=73)).isoformat(timespec='seconds').replace('+00:00','Z')
def fetch(dataset, start_time, end_time):
    all_rows=[]
    for page in range(1,21):
        params=urllib.parse.urlencode({'startTime':start_time,'endTime':end_time,'pageSize':20000,'page':page,'sortOrder':'asc'})
        url=f'https://data.fingrid.fi/api/datasets/{dataset}/data?{params}'
        req=urllib.request.Request(url,headers={'x-api-key':key,'Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=35) as response:
            obj=json.load(response)
        rows=obj if isinstance(obj,list) else obj.get('data',obj.get('items',[]))
        if not isinstance(rows,list):raise ValueError(f'Tuntematon Fingrid-vastaus: {str(obj)[:200]}')
        all_rows.extend(rows)
        if len(rows)<20000:break
        time.sleep(2.2)
    return all_rows
actual=fetch(181,start,now.isoformat(timespec='seconds').replace('+00:00','Z'))
time.sleep(2.2)
forecast=fetch(245,start,end)
if not actual or not forecast:raise RuntimeError('Fingrid ei palauttanut toteumaa ja ennustetta; vanhaa tiedostoa ei korvata.')
Path('wind.json').write_text(json.dumps({'updated':now.isoformat(),'actual':actual,'forecast':forecast},ensure_ascii=False),encoding='utf-8')
print('Toteumapisteitä:',len(actual),'ennustepisteitä:',len(forecast))
