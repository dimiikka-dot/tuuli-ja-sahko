import json
import urllib.request

url = "https://porssisahkon.fi/api/v1/prices"

req = urllib.request.Request(
    url,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }
)

with urllib.request.urlopen(req, timeout=30) as response:
    data = json.load(response)

print("Rajapinnan palauttamat tiedot:")
print(json.dumps(data, indent=2, ensure_ascii=False)[:3000])

if not isinstance(data, dict):
    raise RuntimeError("Rajapinta ei palauttanut JSON-objektia.")

prices = data.get("prices", [])
