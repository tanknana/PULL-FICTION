"""Fetch Pull Fiction's upcoming Raid-Helper events for the public guild page."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SERVER_ID = "1469765538740830270"
OUTPUT = Path(__file__).with_name("raids.json")
API_BASE = "https://raid-helper.xyz/api/v4"
EVENTS_PATH = "/servers/{server_id}/events"


def get_json(url, api_key):
    request = Request(url, headers={
        "Authorization": api_key,
        "Accept": "application/json",
        "User-Agent": "PullFictionGuildSite/1.0",
    })
    with urlopen(request, timeout=20) as response:
        try:
            return json.load(response)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Raid-Helper answered, but the response was not JSON; check the API URL.") from exc


def records(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("events", "postedEvents", "scheduledEvents", "data"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
            if isinstance(value, dict):
                nested = records(value)
                if nested:
                    return nested
    return []


def first(item, *keys):
    for key in keys:
        value = item.get(key)
        if value not in (None, ""):
            return value
    return None


def normalise_signups(raw_signups):
    if isinstance(raw_signups, dict):
        raw_signups = list(raw_signups.values())
    if not isinstance(raw_signups, list):
        return []
    signups = []
    for signup in raw_signups:
        if isinstance(signup, str):
            signups.append({"name": signup, "role": "", "status": ""})
            continue
        if not isinstance(signup, dict):
            continue
        user = signup.get("user") or signup.get("member") or signup.get("character") or {}
        name = first(signup, "characterName", "displayName", "userName", "username", "discordName", "name")
        if not name and isinstance(user, dict):
            name = first(user, "displayName", "global_name", "username", "name")
        elif not name and isinstance(user, str):
            name = user
        role = first(signup, "role", "class", "spec", "position", "signupRole", "roleName") or ""
        if isinstance(role, dict):
            role = first(role, "name", "label", "title") or ""
        status = first(signup, "status", "signupStatus", "state") or ""
        if isinstance(status, dict):
            status = first(status, "name", "label") or ""
        signups.append({
            "name": str(name or "").strip(),
            "role": str(role).strip(),
            "status": str(status).strip(),
        })
    return signups


def find_signups(payload):
    if not isinstance(payload, dict):
        return []
    for key in ("signUps", "signups", "sign_ups", "attendees", "participants", "signedUpUsers"):
        if key in payload:
            return normalise_signups(payload[key])
    for key in ("event", "data", "eventData"):
        found = find_signups(payload.get(key))
        if found:
            return found
    return []


def normalise(item):
    event_id = first(item, "id", "eventId", "event_id")
    title = first(item, "title", "name", "eventTitle", "eventName") or "Raid de guilde"
    start = first(item, "startTime", "starttime", "startAt", "start", "date", "eventTime")
    raw_signups = first(item, "signUps", "signups", "sign_ups", "attendees", "participants", "signedUpUsers") or []
    signups = normalise_signups(raw_signups)
    signup_count = first(item, "signupCount", "signUpCount", "signup_count", "signupsCount")
    try:
        signup_count = int(signup_count) if signup_count is not None else None
    except (TypeError, ValueError):
        signup_count = None
    channel = first(item, "channelId", "channelid", "channel_id")
    url = first(item, "url", "eventUrl", "event_url")
    if not url and event_id:
        url = "https://raid-helper.xyz/event/" + str(event_id)
    return {
        "id": str(event_id or ""),
        "title": str(title),
        "startTime": start,
        "signupCount": len(signups) if signups else (signup_count if signup_count is not None else (len(raw_signups) if isinstance(raw_signups, (list, dict)) else 0)),
        "signups": signups,
        "channelId": str(channel or ""),
        "url": str(url or ""),
    }


def main():
    api_key = os.environ.get("RH_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GitHub Actions secret RH_API_KEY")

    payload = None
    failures = []
    override = os.environ.get("RH_EVENTS_URL", "").strip()
    candidates = [override.format(server_id=SERVER_ID)] if override else [
        API_BASE + EVENTS_PATH.format(server_id=SERVER_ID)
    ]
    for url in candidates:
        try:
            payload = get_json(url, api_key)
            print("Raid-Helper events endpoint responded.")
            break
        except HTTPError as exc:
            failures.append(f"HTTP {exc.code}")
            if exc.code in (401, 403):
                raise RuntimeError("Raid-Helper rejected the key (HTTP " + str(exc.code) + ")")
        except (URLError, TimeoutError) as exc:
            failures.append(type(exc).__name__)
    if payload is None:
        raise RuntimeError("Could not read Raid-Helper events. Check the server key, server ID, or current API endpoint. " + "; ".join(failures))

    events = [normalise(item) for item in records(payload) if isinstance(item, dict)]
    detail_urls = (
        API_BASE + "/events/{event_id}",
        "https://raid-helper.dev/api/event/{event_id}",
    )
    detail_count = 0
    for event in events:
        if not event["id"] or any(signup.get("name") for signup in event["signups"]):
            continue
        for template in detail_urls:
            try:
                detail = get_json(template.format(event_id=event["id"]), api_key)
            except (HTTPError, URLError, TimeoutError, ValueError):
                continue
            detailed_signups = find_signups(detail)
            if detailed_signups:
                event["signups"] = detailed_signups
                event["signupCount"] = len(detailed_signups)
                detail_count += 1
                break
    print(f"Loaded signup details for {detail_count} event(s).")
    now = datetime.now(timezone.utc)
    history_cutoff = now - timedelta(days=90)
    future = []
    past = []
    for event in events:
        try:
            raw = event["startTime"]
            if isinstance(raw, (int, float)):
                dt = datetime.fromtimestamp(raw / 1000 if raw > 10_000_000_000 else raw, timezone.utc)
            elif isinstance(raw, str):
                dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
            else:
                continue
            if dt >= now:
                event["startTime"] = dt.astimezone(timezone.utc).isoformat()
                future.append(event)
            elif dt >= history_cutoff:
                event["startTime"] = dt.astimezone(timezone.utc).isoformat()
                past.append(event)
        except (ValueError, TypeError, OverflowError):
            continue
    future.sort(key=lambda item: item["startTime"])
    past.sort(key=lambda item: item["startTime"], reverse=True)
    OUTPUT.write_text(json.dumps({
        "lastUpdated": now.isoformat(),
        "error": None,
        "events": future,
        "pastEvents": past[:20],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(future)} upcoming event(s).")
    print(f"Saved {sum(len(event['signups']) for event in future)} named signup record(s) across upcoming events.")
    print(f"Saved {min(len(past), 20)} past event(s) from the last 90 days.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Sync failed: " + str(exc), file=sys.stderr)
        sys.exit(1)
