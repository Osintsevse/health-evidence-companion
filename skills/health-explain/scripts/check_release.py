"""Offline decision helper. The host owns consent, storage and public retrieval."""
import json
import re
import sys
from datetime import date, datetime, timezone

ASSET = "health-evidence-companion-chatgpt-plugin.zip"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def version(value):
    match = VERSION.fullmatch(value) if isinstance(value, str) and len(value) <= 64 else None
    return tuple(map(int, match.groups())) if match else None


def decide(request, today):
    installed = version(request.get("installed"))
    manual = request.get("manual") is True
    if not installed:
        return {"action": "unknown" if manual else "skip"}
    state = request.get("state")
    if not manual:
        if not isinstance(state, dict) or state.get("enabled") is not True:
            return {"action": "skip"}
        try:
            last = date.fromisoformat(state.get("last_attempt"))
        except (TypeError, ValueError):
            return {"action": "skip"}
        if last.isoformat() != state["last_attempt"] or (today - last).days < 30:
            return {"action": "skip"}
    if "release" not in request:
        result = {"action": "fetch"}
        if not manual:
            result["reserve_last_attempt"] = today.isoformat()
        return result

    release = request["release"]
    unknown = {"action": "unknown"}
    if not isinstance(release, dict) or release.get("draft") is not False or release.get("prerelease") is not False:
        return unknown
    tag = release.get("tag_name")
    latest = version(tag[1:]) if isinstance(tag, str) and tag.startswith("v") else None
    assets = release.get("assets")
    if not latest or not isinstance(assets, list) or not any(
        isinstance(item, dict) and item.get("name") == ASSET and item.get("state") == "uploaded"
        and type(item.get("size")) is int and item["size"] > 0 for item in assets
    ):
        return unknown
    if latest <= installed:
        return {"action": "no_update", "latest": tag}
    if not manual and state.get("last_notified") == tag:
        return {"action": "skip"}
    return {"action": "notify", "latest": tag}


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
        result = decide(data, datetime.now(timezone.utc).date()) if isinstance(data, dict) else {"action": "unknown"}
    except ValueError:
        result = {"action": "unknown"}
    print(json.dumps(result))
