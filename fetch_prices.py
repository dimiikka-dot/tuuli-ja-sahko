import json
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

BASE = "https://sahkonhintahuomenna.fi/api/v1/fi/"

def hae_hinnat(paiva):
    url = BASE + paiva + ".json"

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TuuliJaSahko/1.0",
            "Accept": "application/json"
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)

    except urllib.error.HTTPError as e:
        if paiva == "tomorrow" and e.code == 404:
            print("Huomisen hintoja ei vielä julkaistu.")
            return {"prices": []}
        raise


kaikki_hinnat = []

for paiva in ["today", "tomorrow"]:
    data = hae_hinnat(paiva)

    for item in data.get("prices", []):
        aika = datetime.fromisoformat(item["start"])

        kaikki_hinnat.append({
            "date": aika.date().isoformat(),
            "hour": aika.hour,
            "start_utc": aika.astimezone(
                timezone.utc
            ).isoformat(),
            "price_cents_kwh": item[
                "cents_per_kWh_incl_vat"
            ]
        })

if not kaikki_hinnat:
    raise RuntimeError("Hintatietoja ei löytynyt.")

tulos = {
    "area": "FI",
    "timezone": "Europe/Helsinki",
    "currency": "EUR",
    "prices": kaikki_hinnat
}

Path("prices.json").write_text(
    json.dumps(tulos, ensure_ascii=False),
    encoding="utf-8"
)

print(f"Tallennettu {len(kaikki_hinnat)} hintajaksoa.")
