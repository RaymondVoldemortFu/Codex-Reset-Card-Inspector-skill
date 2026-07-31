#!/usr/bin/env python3
"""Read Codex rate limits and reset-card expirations without exposing credentials."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def find_codex(explicit: str | None) -> str:
    if explicit:
        path = Path(explicit).expanduser()
        if path.is_file():
            return str(path)
        raise FileNotFoundError(f"Codex executable not found: {path}")

    candidates: list[Path] = []
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        root = Path(local_app_data) / "OpenAI" / "Codex" / "bin"
        if root.is_dir():
            candidates.extend(root.glob("*/codex.exe"))

    # Prefer the executable bundled with the desktop app. A PATH entry may be
    # an npm/PowerShell wrapper for a different CLI build that returns only the
    # reset-card count and omits the card detail rows.
    desktop_builds = [path for path in candidates if path.is_file()]
    if desktop_builds:
        return str(max(desktop_builds, key=lambda path: path.stat().st_mtime))

    on_path = shutil.which("codex.exe") or shutil.which("codex")
    if on_path:
        return on_path

    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        candidates.append(Path(user_profile) / ".codex" / "bin" / "codex.exe")

    existing = [path for path in candidates if path.is_file()]
    if not existing:
        raise FileNotFoundError(
            "Could not find codex. Pass --codex with the full codex executable path."
        )
    return str(max(existing, key=lambda path: path.stat().st_mtime))


async def query_rate_limits(codex: str, timeout: float) -> dict[str, Any]:
    process = await asyncio.create_subprocess_exec(
        codex,
        "app-server",
        "--stdio",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    assert process.stdin is not None
    assert process.stdout is not None

    async def send(payload: dict[str, Any]) -> None:
        message = json.dumps(payload, separators=(",", ":")) + "\n"
        process.stdin.write(message.encode("utf-8"))
        await process.stdin.drain()

    async def wait_for_id(request_id: int) -> dict[str, Any]:
        async def read_until_match() -> dict[str, Any]:
            while True:
                line = await process.stdout.readline()
                if not line:
                    raise RuntimeError("Codex app-server closed before replying.")
                try:
                    message = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if message.get("id") == request_id:
                    return message

        return await asyncio.wait_for(read_until_match(), timeout)

    try:
        await send(
            {
                "id": 1,
                "method": "initialize",
                "params": {
                    "clientInfo": {
                        "name": "codex-reset-card-inspector",
                        "version": "1.0",
                    },
                    "capabilities": {"experimentalApi": True},
                },
            }
        )
        initialized = await wait_for_id(1)
        if "error" in initialized:
            raise RuntimeError(f"Codex initialization failed: {initialized['error']}")

        await send({"method": "initialized"})
        await send(
            {
                "id": 2,
                "method": "account/rateLimits/read",
                "params": None,
            }
        )
        response = await wait_for_id(2)
        if "error" in response:
            raise RuntimeError(f"Rate-limit query failed: {response['error']}")
        result = response.get("result")
        if not isinstance(result, dict):
            raise RuntimeError("Codex returned an invalid rate-limit response.")
        return result
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), 3)
        except asyncio.TimeoutError:
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), 2)
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()


def timestamp_record(value: Any) -> dict[str, Any] | None:
    if not isinstance(value, (int, float)):
        return None
    utc_value = datetime.fromtimestamp(value, timezone.utc)
    local_value = utc_value.astimezone()
    return {
        "unix": int(value),
        "local": local_value.isoformat(timespec="seconds"),
        "utc": utc_value.isoformat(timespec="seconds"),
        "local_date": local_value.date().isoformat(),
    }


def sanitize(result: dict[str, Any], target_date: str | None) -> dict[str, Any]:
    rate_limits = result.get("rateLimits") or {}
    primary = rate_limits.get("primary") or {}
    secondary = rate_limits.get("secondary") or {}
    summary = result.get("rateLimitResetCredits") or {}
    raw_cards = summary.get("credits")

    cards: list[dict[str, Any]] = []
    if isinstance(raw_cards, list):
        for card in raw_cards:
            if not isinstance(card, dict):
                continue
            expires = timestamp_record(card.get("expiresAt"))
            if target_date and (not expires or expires["local_date"] != target_date):
                continue
            cards.append(
                {
                    "title": card.get("title"),
                    "description": card.get("description"),
                    "status": card.get("status"),
                    "reset_type": card.get("resetType"),
                    "granted_at": timestamp_record(card.get("grantedAt")),
                    "expires_at": expires,
                }
            )

    return {
        "queried_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "plan_type": rate_limits.get("planType"),
        "used_percent": primary.get("usedPercent"),
        "primary_resets_at": timestamp_record(primary.get("resetsAt")),
        "secondary_resets_at": timestamp_record(secondary.get("resetsAt")),
        "reset_cards_available": summary.get("availableCount"),
        "card_details_returned": isinstance(raw_cards, list),
        "target_date": target_date,
        "matching_cards": cards,
    }


def print_human(data: dict[str, Any]) -> None:
    print(f"Queried at: {data['queried_at']}")
    print(f"Plan: {data.get('plan_type') or 'unknown'}")
    print(f"Rate-limit used: {data.get('used_percent')}%")

    primary = data.get("primary_resets_at")
    if primary:
        print(
            "Primary limit resets: "
            f"{primary['local']} (UTC: {primary['utc']}, Unix: {primary['unix']})"
        )

    print(f"Available reset cards: {data.get('reset_cards_available')}")
    if not data.get("card_details_returned"):
        print("The backend returned a count but no card detail rows.")
        return

    target = data.get("target_date")
    cards = data.get("matching_cards") or []
    if target:
        print(f"Cards expiring on local date {target}: {len(cards)}")
    if not cards:
        print("No matching reset cards.")
        return

    for index, card in enumerate(cards, 1):
        expires = card.get("expires_at")
        print(f"\nCard {index}: {card.get('title') or 'Untitled'}")
        print(f"  Status: {card.get('status') or 'unknown'}")
        print(f"  Reset type: {card.get('reset_type') or 'unknown'}")
        if expires:
            print(f"  Expires local: {expires['local']}")
            print(f"  Expires UTC:   {expires['utc']}")
            print(f"  Unix:          {expires['unix']}")
        else:
            print("  Expires: does not expire or unavailable")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read local Codex reset-card and rate-limit timestamps."
    )
    parser.add_argument("--codex", help="Full path to the codex executable.")
    parser.add_argument(
        "--date",
        help="Only show cards expiring on this local date (YYYY-MM-DD).",
    )
    parser.add_argument("--json", action="store_true", help="Print sanitized JSON.")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Extra read-only attempts when the backend returns a count without details.",
    )
    args = parser.parse_args()
    if args.date:
        try:
            datetime.strptime(args.date, "%Y-%m-%d")
        except ValueError as error:
            parser.error(f"invalid --date value: {error}")
    return args


def main() -> int:
    args = parse_args()
    try:
        codex = find_codex(args.codex)
        result: dict[str, Any] = {}
        for attempt in range(args.retries + 1):
            result = asyncio.run(query_rate_limits(codex, args.timeout))
            reset_cards = result.get("rateLimitResetCredits") or {}
            available = reset_cards.get("availableCount")
            details = reset_cards.get("credits")
            if not (isinstance(available, int) and available > 0 and details is None):
                break
            if attempt == args.retries:
                break
        data = sanitize(result, args.date)
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print_human(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

