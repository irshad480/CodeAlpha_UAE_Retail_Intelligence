"""CodeAlpha Task 1. Verify the saved UAE catalog, rebuild it or collect new HTML."""

import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from catalog import BASE, RAW, ROOT, build, export, verify

AGENT = "CodeAlphaUAEStudent/1.0 (+https://github.com/irshad480)"
PAGE_LIMIT = 10


def page_url(number: int) -> str:
    return BASE if number == 1 else f"{BASE}{number}"


def parse(html: str) -> list[dict]:
    """Read embedded JSON from a script tag without executing JavaScript."""
    soup = BeautifulSoup(html, "html.parser")
    for script in soup.find_all("script"):
        text = script.string or ""
        match = re.search(r"\bvar\s+products\s*=\s*", text)
        if match:
            records, _ = json.JSONDecoder().raw_decode(text[match.end():])
            if isinstance(records, list) and records and all(isinstance(p, dict) for p in records):
                return records
    raise ValueError("No product array found. Check the page layout before collecting again.")


def read_pages(folder: Path = RAW, count: int = PAGE_LIMIT):
    """Require consecutive, correctly sourced pages for a complete rebuild."""
    seen = set()
    for number in range(1, count + 1):
        path = folder / f"page_{number:03}.json"
        page = json.loads(path.read_text(encoding="utf-8-sig"))
        if page["source_url"] != page_url(number):
            raise ValueError(f"Unexpected source URL in {path.name}")
        if datetime.fromisoformat(page["scraped_at"]).tzinfo is None:
            raise ValueError(f"Missing time zone in {path.name}")
        codes = frozenset(str(item.get("code")) for item in page["products"])
        if codes in seen:
            raise ValueError(f"Repeated page in {path.name}")
        seen.add(codes)
        yield page


def fetch(session: requests.Session, url: str) -> str:
    response = session.get(url, timeout=45, allow_redirects=False)
    if response.status_code != 200:
        raise ValueError(f"HTTP {response.status_code} at {url}. Collection stopped.")
    return response.content.decode("utf-8-sig")


def collect(folder: Path, count: int) -> None:
    """Stop on restrictions or errors and keep any completed page checkpoints."""
    folder.mkdir(parents=True, exist_ok=False)
    with requests.Session() as session:
        session.headers.update({"User-Agent": AGENT})
        policy = RobotFileParser()
        rules = fetch(session, BASE + "robots.txt")
        if not re.search(r"(?im)^\s*user-agent\s*:", rules):
            raise ValueError("Unrecognized robots.txt response")
        policy.parse(rules.splitlines())
        delay = max(10, policy.crawl_delay(AGENT) or 0)
        rate = policy.request_rate(AGENT)
        if rate and rate.requests:
            delay = max(delay, rate.seconds / rate.requests)
        seen = set()
        for number in range(1, count + 1):
            url = page_url(number)
            if not policy.can_fetch(AGENT, url):
                raise ValueError(f"robots.txt disallows {url}. Collection stopped.")
            time.sleep(delay)
            records = parse(fetch(session, url))
            codes = frozenset(str(item.get("code")) for item in records)
            if codes in seen:
                raise ValueError(f"Repeated page at {url}. Collection stopped.")
            seen.add(codes)
            page = {
                "source_url": url,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
                "products": records,
            }
            path = folder / f"page_{number:03}.json"
            path.write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Page {number} saved with {len(records)} entries.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rebuild", action="store_true", help="Write an offline copy under runs/")
    mode.add_argument("--live", type=int, choices=range(1, PAGE_LIMIT + 1), metavar="N",
                      help="Collect 1 to 10 public catalog pages into a separate run")
    args = parser.parse_args()
    try:
        if not args.rebuild and args.live is None:
            pages = list(read_pages())
            verify(build(pages), pages=pages)
            return
        run = ROOT / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        run.mkdir(parents=True, exist_ok=False)
        print(f"Output folder: {run}")
        if args.live:
            collect(run / "raw", args.live)
            pages = read_pages(run / "raw", args.live)
        else:
            pages = read_pages()
        pages = list(pages)
        export(run / "processed", build(pages), pages)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, requests.RequestException) as error:
        parser.exit(1, f"Stopped: {error}\n")


if __name__ == "__main__":
    main()
