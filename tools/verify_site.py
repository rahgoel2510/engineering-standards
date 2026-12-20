#!/usr/bin/env python3
"""Verify a built or deployed site. Standard library only.

  verify_site.py links <site-dir>
      Offline: every local href/src in every HTML page must point at a file that exists.
  verify_site.py live <base-url> <site-dir> [--sha SHA] [--title TEXT] [--wait SECONDS]
      Online: the deployed site must answer, show the expected title, serve every page
      and key asset from <site-dir>, and report the commit it was built from.

Exit code 0 when every check passes, 1 otherwise. Writes a Markdown report to
$GITHUB_STEP_SUMMARY when that variable is set.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

UA = "site-verifier/1.0"


class _Refs(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        for key in ("href", "src"):
            v = a.get(key)
            if v and tag in ("a", "link", "script", "img", "source"):
                self.refs.append(v)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def _parse(path: Path) -> _Refs:
    p = _Refs()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    return p


def _local(ref: str) -> bool:
    return not ref.startswith(("http:", "https:", "mailto:", "tel:", "javascript:", "data:", "#", "//"))


def check_links(site: Path) -> list[str]:
    errors: list[str] = []
    pages = sorted(site.rglob("*.html"))
    for page in pages:
        for ref in _parse(page).refs:
            if not _local(ref):
                continue
            target = urllib.parse.unquote(ref.split("#", 1)[0].split("?", 1)[0])
            if not target:
                continue
            dest = (page.parent / target).resolve() if not target.startswith("/") else (site / target.lstrip("/")).resolve()
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.exists():
                errors.append(f"{page.relative_to(site).as_posix()} -> {ref}")
    print(f"links: {len(pages)} pages checked, {len(errors)} broken")
    return errors


def _get(url: str, timeout: int = 30) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:
        return 0, b""


def check_live(base: str, site: Path, sha: str | None, title: str | None, wait: int) -> tuple[list[str], list[str]]:
    base = base.rstrip("/") + "/"
    errors: list[str] = []
    notes: list[str] = []
    deadline = time.time() + wait
    attempt = 0
    while True:  # the CDN can lag a few minutes behind a deploy
        attempt += 1
        status, body = _get(base + f"build-info.json?cb={int(time.time())}")
        info = {}
        if status == 200:
            try:
                info = json.loads(body)
            except ValueError:
                info = {}
        if status == 200 and (not sha or info.get("sha") == sha):
            break
        if time.time() >= deadline:
            errors.append(f"build-info.json: status {status}, sha {info.get('sha')} (expected {sha})")
            break
        time.sleep(15)
    if info:
        notes.append(f"Live build: commit `{str(info.get('sha',''))[:7]}`, built {info.get('built_at','?')} (after {attempt} attempt(s)).")

    status, body = _get(base)
    if status != 200:
        errors.append(f"home page: status {status}")
    elif title:
        live_title = _parse_title(body)
        if title not in live_title:
            errors.append(f"home page title is '{live_title}', expected it to contain '{title}'")

    pages = sorted(p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file() and p.suffix in (".html", ".css", ".js", ".json", ".webp", ".svg", ".png"))
    bad: list[str] = []

    def probe(rel: str) -> tuple[str, int]:
        code, _ = _get(base + urllib.parse.quote(rel))
        if code in (0, 404, 500, 502, 503):  # one retry for transient errors
            time.sleep(2)
            code, _ = _get(base + urllib.parse.quote(rel))
        return rel, code

    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        for rel, code in ex.map(probe, pages):
            if code != 200:
                bad.append(f"{rel}: {code}")
    errors.extend(bad)
    notes.append(f"Probed {len(pages)} files on the live site, {len(bad)} failed.")
    print("\n".join(notes))
    return errors, notes


def _parse_title(body: bytes) -> str:
    p = _Refs()
    p.feed(body.decode("utf-8", errors="replace"))
    return p.title.strip()


def _summary(lines: list[str]) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("links")
    a.add_argument("site")
    b = sub.add_parser("live")
    b.add_argument("base")
    b.add_argument("site")
    b.add_argument("--sha")
    b.add_argument("--title")
    b.add_argument("--wait", type=int, default=300)
    args = ap.parse_args()

    if args.cmd == "links":
        errs = check_links(Path(args.site))
        _summary(["### Link check", f"{'No broken links.' if not errs else str(len(errs)) + ' broken links:'}"] + [f"- `{e}`" for e in errs[:50]])
    else:
        errs, notes = check_live(args.base, Path(args.site), args.sha, args.title, args.wait)
        _summary(["### Live verification"] + [f"- {n}" for n in notes] + ([f"- FAILED: `{e}`" for e in errs[:50]] if errs else ["- All checks passed."]))
    for e in errs[:50]:
        print("FAIL", e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
