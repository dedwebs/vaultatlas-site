#!/usr/bin/env python3
"""Extra checks a feed update must pass before it can merge without Joe.

Usage: python3 scripts/feed_sanity.py <old-feed.json> <new-feed.json>
Run after scripts/validate_feed.py (schema and cross-field rules).
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

MAX_BYTES = 32 * 1024
MAX_EVENTS = 40


def parse(raw):
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


old_path, new_path = sys.argv[1], sys.argv[2]
with open(new_path, "rb") as f:
    raw = f.read()
old = json.load(open(old_path, encoding="utf-8"))
new = json.loads(raw)
now = datetime.now(timezone.utc)
errors = []

if len(raw) > MAX_BYTES:
    errors.append(f"feed is {len(raw)} bytes, over {MAX_BYTES}")
if new["schemaVersion"] != old["schemaVersion"]:
    errors.append("schemaVersion changed; that needs a person")
if parse(new["updatedAt"]) <= parse(old["updatedAt"]):
    errors.append("updatedAt is not newer than the feed on main")
if parse(new["updatedAt"]) < now - timedelta(days=2):
    errors.append("updatedAt is more than two days old")
if parse(new["updatedAt"]) > now + timedelta(hours=1):
    errors.append("updatedAt is in the future")
if len(new["events"]) > MAX_EVENTS:
    errors.append(f"more than {MAX_EVENTS} events")

n = new["nukeCodes"]
if n.get("alpha") and n.get("validTo") and parse(n["validTo"]) <= now:
    errors.append("nuke codes are already expired")
for url in n.get("sources") or []:
    if urlparse(url).scheme != "https":
        errors.append(f"source is not https: {url}")

if errors:
    print("feed sanity: FAIL")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print("feed sanity: OK")
