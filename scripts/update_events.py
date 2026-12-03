"""Daily auto-updater for Cairo Concierge Guide.
Filters expired events based on Africa/Cairo time and updates metadata.
Extend `fetch_new_events()` with your RSS/API/Google Sheet sources.
"""
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

CAIRO_TZ = timezone(timedelta(hours=2))
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "events.json"

def fetch_new_events():
    # Add your custom API, RSS, or Google Sheet CSV fetch logic here
    return []

def main():
    now = datetime.now(CAIRO_TZ)
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    existing = payload.get("listings", [])

    # Merge any newly fetched events without duplicates
    seen_ids = {item["id"] for item in existing}
    for item in fetch_new_events():
        if item.get("id") and item["id"] not in seen_ids:
            existing.append(item)
            seen_ids.add(item["id"])

    active = []
    expired_count = 0
    for item in existing:
        end_str = item.get("endDate")
        if end_str:
            end_dt = datetime.fromisoformat(end_str)
            if end_dt < now and not item.get("isDaily"):
                expired_count += 1
                continue
        active.append(item)

    payload["listings"] = active
    payload["expiredArchivedCount"] = expired_count
    payload["lastUpdated"] = now.isoformat(timespec="minutes")
    DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {len(active)} active listings; archived {expired_count} expired.")

if __name__ == "__main__":
    main()
