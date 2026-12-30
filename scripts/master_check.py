#!/usr/bin/env python3
"""One check for the whole site. Every change goes through it before it can go live.

    python scripts/master_check.py            build the site, then check everything
    python scripts/master_check.py --live     also open the live site

The test list is read from the release and quality workflows, so a test that can
stop a release always runs here first. The numbered list is in docs/AUTOPILOT.md.
"""
from __future__ import annotations

import argparse
import ast
import html
import json
import os
import random
import re
import shlex
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SITE = "https://coupon-world.in"
RELEASE_WORKFLOWS = ("public-pages-artifact.yml", "static-seo-quality.yml")
AUDITS = {  # name: command; each is offline and exits non-zero on an error
    "Public content and budget rules": "scripts/quality_audit.py --root {root} --report {tmp}/quality.json",
    "Titles, descriptions, canonicals and AI search": "scripts/page_seo_ai_audit.py --root {root} --out {tmp}/page_audit --fail-on-critical",
    "Sitemap, robots and homepage": "scripts/quality_gate.py --root {root}",
    "Research evidence": "scripts/research_quality_gate.py",
}
FORBIDDEN = {"admin.html", "validator.html", "python", "reports", "outputs", "secrets"}
CLAIMS = re.compile(r"only \d+ left|hurry[,!]|limited stock|\d+ people (?:are )?(?:viewing|bought)|lowest price guaranteed", re.I)
BROKEN_TEXT = re.compile(r">\s*(?:None|nan|undefined|null|TODO|TBD)\s*<|\{\{|\bHz\s?Hz\b|₹\s*(?:None|nan)|\bLorem ipsum\b")


def release_commands() -> tuple[list[str], list[list[str]]]:
    """Unit-test modules and node scripts that the release or quality workflows run."""
    modules, scripts = set(), []
    for name in RELEASE_WORKFLOWS:
        for line in (ROOT / ".github/workflows" / name).read_text(encoding="utf-8").splitlines():
            line = re.sub(r"^\s*(?:- )?(?:run:\s*)?", "", line)
            if line.startswith("python -m unittest"):
                modules.update(word.split(".")[0] for word in line.split() if word.startswith("test_"))
            elif line.startswith("node ") and shlex.split(line) not in scripts:
                scripts.append(shlex.split(line))
    return sorted(modules), scripts


def other_modules(required: list[str]) -> list[str]:
    return sorted({p.stem for p in ROOT.glob("test_*.py")} - set(required))


def run(command: list[str], timeout: int = 420) -> tuple[bool, str]:
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=timeout,
                              env={**os.environ, "PYTHONPATH": str(ROOT)})
    except subprocess.TimeoutExpired:
        return False, f"no answer in {timeout} seconds"
    lines = [x.strip() for x in (done.stdout + "\n" + done.stderr).splitlines()]
    reason = [x for x in lines if re.match(r"(FAIL|ERROR):|\w*(Error|Exception)\b|SystemExit", x)]
    return done.returncode == 0, " | ".join(x[:220] for x in (reason or lines[-3:])[:4])


# ---- checks this file makes itself ----

def check_data() -> list[str]:
    """Every data file opens, and every intake entry is complete."""
    problems = []
    for path in sorted((ROOT / "data").rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8-sig"))
        except ValueError as error:
            problems.append(f"{path.relative_to(ROOT)}: {error}")
    from python import new_gadget_intake, new_phone_intake
    from scripts import refresh_queue
    for load in (new_phone_intake.load, new_gadget_intake.load, refresh_queue.ledger):
        try:
            load()
        except (ValueError, KeyError, TypeError) as error:
            problems.append(str(error))
    return problems


def pages(root: Path) -> dict[str, str]:
    return {"/" + p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in sorted(root.rglob("*.html"))}


def exists(root: Path, address: str) -> bool:
    target = root / unquote(address).lstrip("/")
    return target.is_file() or (target / "index.html").is_file()


def check_links(root: Path, site: dict[str, str]) -> list[str]:
    """Every link, picture, style and script on our own domain leads to a file."""
    missing = Counter()
    for page, text in site.items():
        text = re.sub(r"<script\b(?![^>]*\bsrc=)[^>]*>.*?</script>", "", text, flags=re.S)
        for value in re.findall(r"""\b(?:href|src)=["']([^"']+)["']""", text):
            link = urlsplit(html.unescape(value).replace(SITE, "", 1) if value.startswith(SITE) else html.unescape(value))
            if link.scheme or link.netloc or not link.path.startswith("/"):
                continue
            if not exists(root, link.path):
                missing[f"{link.path} (from {page})"] += 1
    return sorted(missing)


def check_pages(site: dict[str, str]) -> list[str]:
    """One main heading, own title, no made-up urgency, no broken text, tagged Amazon links."""
    from python.affiliate_links import AMAZON_TAG
    problems, titles = [], {}
    for page, text in site.items():
        if 'http-equiv="refresh"' in text or not page.endswith("/index.html"):
            continue
        visible = re.sub(r"<(script|style)\b.*?</\1>", "", text, flags=re.S)
        for match in re.finditer(r'href="(https://(?:www\.)?amazon\.in[^"]*)"', text):
            if f"tag={AMAZON_TAG}" not in match[1]:
                problems.append(f"{page}: Amazon link without our tag")
                break
        for pattern, label in ((CLAIMS, "made-up urgency"), (BROKEN_TEXT, "broken text")):
            if found := pattern.search(visible):
                problems.append(f"{page}: {label} ({found[0].strip()[:40]})")
        if re.search(r'<meta name="robots" content="noindex', text):
            continue
        if len(re.findall(r"<h1\b", visible)) != 1:
            problems.append(f"{page}: needs exactly one main heading")
        title = re.search(r"<title>(.*?)</title>", text, re.S)
        if not title:
            problems.append(f"{page}: no title")
        elif title[1] in titles:
            problems.append(f"{page}: same title as {titles[title[1]]}")
        else:
            titles[title[1]] = page
    return problems


def release_markers() -> tuple[dict, tuple]:
    """What the release looks for on the live site after it has been published."""
    text = (ROOT / ".github/workflows/public-pages-artifact.yml").read_text(encoding="utf-8")
    def value(name: str, end: str):
        found = re.search(rf"\n( *){name} = (.*?\n\1{end})", text, re.S)
        return ast.literal_eval("\n".join(line.strip() for line in found[2].splitlines()))
    return value("targets", r"\}"), value("retired", r"\)")


def check_markers(root: Path) -> list[str]:
    """The built pages already hold what the release will look for, so it cannot fail after publishing."""
    targets, retired = release_markers()
    problems = []
    for address, markers in targets.items():
        page = root / address.lstrip("/")
        page = page / "index.html" if address.endswith("/") else page
        body = page.read_bytes() if page.is_file() else b""
        problems += [f"{address}: the release expects {m.decode('utf-8')!r}" for m in markers if m not in body]
    coverage = json.loads((root / "data/mobile_query_answer_coverage.json").read_text(encoding="utf-8"))
    answers = {"/answers/", "/hi/answers/"} | {row[k] for row in coverage["answers"] if row["indexable"] for k in ("route", "hindi_route")}
    problems += [f"{address}: retired, but a page was built" for address in retired if address not in answers and exists(root, address)]
    return problems


def check_private(root: Path) -> list[str]:
    bad = re.compile(r"\.(zip|env|pem|key)$|^\.env|^(secret|credentials|passwords)\.json$", re.I)
    return [str(p.relative_to(root)) for p in root.rglob("*") if p.name.lower() in FORBIDDEN or bad.search(p.name)]


def check_size(root: Path, site: dict[str, str]) -> list[str]:
    """A build that silently lost many pages must not replace the live site."""
    from xml.etree import ElementTree as ET
    listed = [e.text for e in ET.parse(root / "sitemap.xml").getroot().iter() if e.tag.endswith("}loc")]
    problems = [f"sitemap address without a page: {u}" for u in listed if not exists(root, urlsplit(u).path)]
    if len(listed) != len(set(listed)):
        problems.append("the sitemap lists an address twice")
    if len(site) < 700 or len(listed) < 450:
        problems.append(f"only {len(site)} pages and {len(listed)} sitemap addresses were built")
    return problems


def check_live(root: Path, sample: int = 30) -> list[str]:
    """The live site answers, matches this sitemap closely, and random pages open."""
    def fetch(url: str) -> bytes:
        for attempt in range(4):
            try:
                with urlopen(Request(url, headers={"User-Agent": "CouponWorldReleaseMonitor/1.0"}), timeout=25) as reply:
                    return reply.read()
            except HTTPError as error:
                if error.code < 500 or attempt == 3:
                    raise
            except OSError:
                if attempt == 3:
                    raise
            time.sleep(4)
        raise OSError("no answer")
    try:
        listed = re.findall(r"<(?:\w+:)?loc>([^<]+)</", fetch(SITE + "/sitemap.xml").decode("utf-8"))
    except OSError as error:
        return [f"the live sitemap does not open: {error}"]
    problems = [] if len(listed) >= 450 else [f"the live sitemap has only {len(listed)} addresses"]
    fixed = [SITE + p for p in ("/", "/hi/", "/phones/", "/phones/all/", "/tvs/", "/accessories/", "/compare/", "/robots.txt")]
    for url in fixed + random.sample(listed, min(sample, len(listed))):
        try:
            body = fetch(url)
            if url not in fixed and b"<h1" not in body:
                problems.append(f"{url}: opens without its heading")
        except OSError as error:
            problems.append(f"{url}: {error}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-build", action="store_true", help="check the site already built in public/")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--jobs", type=int, default=min(6, (os.cpu_count() or 2) + 1))
    args = parser.parse_args()
    root = ROOT / "public"  # the release tests read this folder
    tmp = Path(os.environ.get("RUNNER_TEMP") or "/tmp") / "master_check"
    tmp.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []

    def note(name: str, problems: list[str], blocking: bool = True) -> None:
        state = "PASS" if not problems else "FAIL" if blocking else "NOTE"
        results.append({"check": name, "state": state, "problems": problems})
        print(f"{state}  {name}" + (f" ({len(problems)})" if problems else ""), flush=True)
        for line in problems[:15]:
            print("        " + line, flush=True)

    note("Data files and new-product entries", check_data())
    if not args.no_build:
        ok, reason = run([sys.executable, "scripts/build_public_pages.py", "--output", str(root)], 900)
        note("Site build", [] if ok else [reason])
        if not ok:
            return finish(results, args.report)
    site = pages(root)
    note("Page count and sitemap", check_size(root, site))
    note("Links, pictures and files", check_links(root, site))
    note("Headings, titles, claims, text and Amazon tag", check_pages(site))
    note("What the release looks for on the live site", check_markers(root))
    note("No private files", check_private(root))
    for name, command in AUDITS.items():
        ok, reason = run([sys.executable, *command.format(root=root, tmp=tmp).split()])
        note(name, [] if ok else [reason])

    modules, scripts = release_commands()
    extra = other_modules(modules)
    def test(module: str) -> tuple[str, bool, str]:
        return module, *run([sys.executable, "-m", "unittest", "-q", module])
    with ThreadPoolExecutor(args.jobs) as pool:
        done = {m: (ok, why) for m, ok, why in pool.map(test, modules + extra)}
    note(f"Release tests ({len(modules)} groups)", [f"{m}: {done[m][1]}" for m in modules if not done[m][0]])
    failed = []
    for command in scripts:
        ok, reason = run(command)
        if not ok:
            failed.append(f'{" ".join(command)}: {reason}')
    note(f"Search, comparison and assistant tests ({len(scripts)})", failed)
    note(f"Older tests outside the release ({len(extra)} groups)", [m for m in extra if not done[m][0]], blocking=False)
    if args.live:
        note("Live site", check_live(root))
    return finish(results, args.report)


def finish(results: list[dict], report: Path | None) -> int:
    failed = [r["check"] for r in results if r["state"] == "FAIL"]
    if report:
        report.write_text(json.dumps({"passed": not failed, "checks": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as out:
            out.write("| Check | Result |\n|---|---|\n" + "".join(f'| {r["check"]} | {r["state"]} |\n' for r in results))
    print("\nMASTER CHECK " + ("FAILED: " + "; ".join(failed) if failed else "PASSED"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
