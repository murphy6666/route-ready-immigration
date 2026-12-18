#!/usr/bin/env python3
"""Refresh RouteReady's cached official immigration-feed snapshot."""
from __future__ import annotations

import email.utils
import html
from html.parser import HTMLParser
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "data" / "immigration-updates.json"
USER_AGENT = "RouteReady official-feed sync/1.0 (+https://github.com/murphy6666/route-ready-immigration)"

FEEDS = [
    {
        "id": "ukvi",
        "name": "UK Visas and Immigration",
        "region": "United Kingdom",
        "feed_url": "https://www.gov.uk/government/organisations/uk-visas-and-immigration.atom",
        "source_url": "https://www.gov.uk/government/organisations/uk-visas-and-immigration",
        "allowed_domains": ("gov.uk",),
    },
    {
        "id": "home-office",
        "name": "UK Home Office",
        "region": "United Kingdom",
        "feed_url": "https://www.gov.uk/government/organisations/home-office.atom",
        "source_url": "https://www.gov.uk/government/organisations/home-office",
        "allowed_domains": ("gov.uk",),
    },
    {
        "id": "ircc",
        "name": "Immigration, Refugees and Citizenship Canada",
        "region": "Canada",
        "feed_url": "https://api.io.canada.ca/io-server/gc/news/en/v2?dept=departmentofcitizenshipandimmigration&sort=publishedDate&orderBy=desc&publishedDate%3E=2021-07-23&pick=50&format=atom&atomtitle=Immigration,%20Refugees%20and%20Citizenship%20Canada",
        "source_url": "https://www.canada.ca/en/immigration-refugees-citizenship/news/rss.html",
        "allowed_domains": ("canada.ca",),
    },
]

KEYWORDS = re.compile(
    r"\b(immigration|immigrant|migration|migrant|visa|visas|passport|entry|border|"
    r"citizenship|nationality|travel authori[sz]ation|\beta\b|evisa|e-visa|"
    r"visitor|refugee|asylum|work permit|study permit|sponsor|settlement|transit)\b",
    re.IGNORECASE,
)


class PlainText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].split(":")[-1].lower()


def child_text(element: ET.Element, names: tuple[str, ...]) -> str:
    for child in element:
        if local_name(child.tag) in names:
            value = "".join(child.itertext()).strip()
            if value:
                return value
    return ""


def plain_text(value: str) -> str:
    parser = PlainText()
    try:
        parser.feed(html.unescape(value))
        parser.close()
        value = " ".join(parser.parts)
    except Exception:
        value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def iso_date(value: str) -> str:
    if not value:
        return ""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = email.utils.parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return ""
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def approved_url(value: str, base_url: str, allowed_domains: tuple[str, ...]) -> str:
    candidate = urllib.parse.urljoin(base_url, value.strip())
    parsed = urllib.parse.urlparse(candidate)
    host = (parsed.hostname or "").lower()
    allowed = any(host == domain or host.endswith("." + domain) for domain in allowed_domains)
    if parsed.scheme != "https" or not allowed:
        return ""
    return urllib.parse.urlunparse(parsed._replace(fragment=""))


def entry_link(entry: ET.Element, base_url: str, allowed_domains: tuple[str, ...]) -> str:
    for child in entry:
        if local_name(child.tag) == "link":
            raw = child.attrib.get("href", "").strip() or (child.text or "").strip()
            if raw:
                checked = approved_url(raw, base_url, allowed_domains)
                if checked:
                    return checked
    return ""


def parse_items(xml_data: bytes, feed: dict) -> list[dict]:
    root = ET.fromstring(xml_data)
    entries = [node for node in root.iter() if local_name(node.tag) in ("entry", "item")]
    items: list[dict] = []
    seen: set[str] = set()
    for entry in entries:
        title = plain_text(child_text(entry, ("title",)))
        url = entry_link(entry, feed["feed_url"], feed["allowed_domains"])
        if not title or not url or url in seen:
            continue
        seen.add(url)
        summary_raw = child_text(entry, ("summary", "description", "content", "encoded"))
        summary = plain_text(summary_raw)
        if not KEYWORDS.search(title + " " + summary):
            continue
        date_raw = child_text(entry, ("published", "updated", "pubdate", "date", "issued"))
        items.append({
            "title": title[:240],
            "summary": summary[:420],
            "url": url,
            "published_at": iso_date(date_raw),
        })
    items.sort(key=lambda item: item["published_at"], reverse=True)
    return items[:15]


def fetch_feed(feed: dict) -> list[dict]:
    request = urllib.request.Request(
        feed["feed_url"],
        headers={"User-Agent": USER_AGENT, "Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = response.read(2_500_000)
    return parse_items(payload, feed)


def main() -> None:
    previous = {}
    if OUTPUT.exists():
        try:
            previous = json.loads(OUTPUT.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            previous = {}
    old_sources = {source.get("id"): source for source in previous.get("sources", [])}
    sources = []
    for feed in FEEDS:
        old = old_sources.get(feed["id"], {})
        try:
            items = fetch_feed(feed)
            sources.append({
                "id": feed["id"],
                "name": feed["name"],
                "region": feed["region"],
                "feed_url": feed["feed_url"],
                "source_url": feed["source_url"],
                "ok": True,
                "items": items,
            })
            print(f"{feed['name']}: fetched {len(items)} relevant items")
        except Exception as exc:  # Keep the previous source snapshot available if one publisher is temporarily unavailable.
            message = f"{type(exc).__name__}: {str(exc)}"[:180]
            print(f"{feed['name']}: feed fetch failed ({message})")
            sources.append({
                "id": feed["id"],
                "name": feed["name"],
                "region": feed["region"],
                "feed_url": feed["feed_url"],
                "source_url": feed["source_url"],
                "ok": False,
                "items": old.get("items", []),
            })

    result = {"schema_version": 1, "sources": sources}
    if result == {"schema_version": 1, "sources": previous.get("sources", [])} and previous.get("updated_at"):
        result["updated_at"] = previous["updated_at"]
    else:
        result["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total = sum(len(source["items"]) for source in sources)
    print(f"Wrote {total} cached items to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
