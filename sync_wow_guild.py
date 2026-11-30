"""Fetch Pull Fiction's WoW Retail roster from the Blizzard Profile API."""
import base64
import json
import os
import sys
from datetime import datetime, timezone
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REALM_SLUG = "archimonde"
GUILD_SLUG = "pullfiction"
REGION = "eu"
OUTPUT = Path(__file__).with_name("guild.json")
USER_AGENT = "PullFictionGuildSite/1.0"
CLASS_NAMES_FR = {
    1: "Guerrier", 2: "Paladin", 3: "Chasseur", 4: "Voleur",
    5: "Prêtre", 6: "Chevalier de la mort", 7: "Chaman", 8: "Mage",
    9: "Démoniste", 10: "Moine", 11: "Druide", 12: "Chasseur de démons",
    13: "Évocateur",
}
RACE_NAMES_FR = {
    1: "Humain", 2: "Orc", 3: "Nain", 4: "Elfe de la nuit", 5: "Mort-vivant",
    6: "Tauren", 7: "Gnome", 8: "Troll", 9: "Gobelin", 10: "Elfe de sang",
    11: "Draeneï", 22: "Worgen", 24: "Pandaren", 27: "Sacrenuit",
    28: "Tauren de Haut-Roc", 29: "Elfe du Vide", 30: "Draeneï sancteforge",
    31: "Troll zandalari", 32: "Kultirassien", 34: "Nain sombrefer",
    35: "Vulpera", 36: "Orc mag'har", 37: "Mécagnome", 52: "Dracthyr",
    70: "Nain terrestre",
}


def request_json(url, headers=None, data=None):
    request = Request(url, data=data, headers=headers or {}, method="POST" if data is not None else "GET")
    with urlopen(request, timeout=30) as response:
        try:
            return json.load(response)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Blizzard returned a response that was not JSON.") from exc


def save_waiting(message):
    OUTPUT.write_text(json.dumps({
        "lastUpdated": None,
        "error": message,
        "guild": "Pull Fiction",
        "realm": "Archimonde",
        "members": [],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    client_id = os.environ.get("BLIZZARD_CLIENT_ID", "").strip()
    client_secret = os.environ.get("BLIZZARD_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        save_waiting("Identifiants de l’API Blizzard à configurer")
        print("Blizzard API credentials are not configured; roster left empty.")
        return

    credentials = base64.b64encode(f"{client_id}:{client_secret}".encode("utf-8")).decode("ascii")
    token_response = request_json(
        "https://oauth.battle.net/token",
        headers={
            "Authorization": "Basic " + credentials,
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": USER_AGENT,
        },
        data=urlencode({"grant_type": "client_credentials"}).encode("ascii"),
    )
    access_token = token_response.get("access_token")
    if not access_token:
        raise RuntimeError("Blizzard did not return an access token.")

    query = urlencode({"namespace": "profile-eu", "locale": "fr_FR"})
    roster_url = (
        f"https://eu.api.blizzard.com/data/wow/guild/{REALM_SLUG}/{GUILD_SLUG}/roster?{query}"
    )
    payload = request_json(roster_url, headers={
        "Authorization": "Bearer " + access_token,
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    })

    members = []
    for entry in payload.get("members", []):
        character = entry.get("character") or {}
        playable_class = character.get("playable_class") or character.get("class") or {}
        playable_race = character.get("playable_race") or character.get("race") or {}
        realm = character.get("realm") or {}
        class_id = playable_class.get("id") if isinstance(playable_class, dict) else None
        class_name = (playable_class.get("name") if isinstance(playable_class, dict) else None)
        if not class_name and class_id is not None:
            class_name = CLASS_NAMES_FR.get(class_id, "")
        race_id = playable_race.get("id") if isinstance(playable_race, dict) else None
        race_name = playable_race.get("name") if isinstance(playable_race, dict) else None
        if not race_name and race_id is not None:
            race_name = RACE_NAMES_FR.get(race_id, "")
        members.append({
            "name": character.get("name", ""),
            "class": class_name or "",
            "classId": class_id,
            "level": character.get("level"),
            "rank": entry.get("rank"),
            "race": race_name or "",
            "raceId": race_id,
            "realm": realm.get("name", "Archimonde"),
        })
    members.sort(key=lambda member: (member["rank"] if member["rank"] is not None else 99, member["name"].casefold()))

    OUTPUT.write_text(json.dumps({
        "lastUpdated": datetime.now(timezone.utc).isoformat(),
        "error": None,
        "guild": payload.get("guild", {}).get("name", "Pull Fiction"),
        "realm": "Archimonde",
        "members": members,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(members)} Blizzard guild roster member(s).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("Blizzard roster sync failed: " + str(exc), file=sys.stderr)
        sys.exit(1)
