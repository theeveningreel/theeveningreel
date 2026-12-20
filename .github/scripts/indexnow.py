#!/usr/bin/env python3
"""IndexNow submitter for The Evening Reel.

Works out which public URLs a push added, changed or removed, waits for
GitHub Pages to finish publishing that push, then sends only those URLs
to IndexNow (Bing, Yandex, Seznam, Naver and others share the list).

Standard library only. Run by .github/workflows/indexnow.yml.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

SITE = "https://theeveningreel.com"
HOST = "theeveningreel.com"
KEY = "7914972c35785ec933f219e2d1343904"
KEY_LOCATION = f"{SITE}/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"

# Collection folder -> (URL prefix from _config.yml permalinks, listing pages
# that change when an item is added or removed)
COLLECTIONS = {
    "_movies": ("/movies/", ["/", "/library/"]),
    "_shorts": ("/did-you-know/", ["/", "/did-you-know/"]),
    "_vintage_tv": ("/vintage-tv/", ["/vintage-tv/"]),
    "_film_history": ("/film-history/", ["/film-history/"]),
}
NEVER_SUBMIT = {"/404.html"}


def log(msg):
    print(msg, flush=True)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def file_at(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def front_matter(text):
    if not text or not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    block = text[3:end] if end != -1 else ""
    fm = {}
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z_]+):\s*(.*?)\s*$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip("\"'")
    return fm


def is_live(fm):
    return fm.get("published", "true").lower() != "false"


def collection_url(path, fm):
    folder, name = path.split("/", 1)
    if fm.get("permalink"):
        return fm["permalink"]
    stem = name.rsplit(".", 1)[0]
    return COLLECTIONS[folder][0] + stem + "/"


def page_url(path, fm):
    if fm.get("permalink"):
        return fm["permalink"]
    if path == "index.html":
        return "/"
    return None


def changed_urls(before, after):
    """Return (live_urls, removed_urls, notes)."""
    live, removed, notes = set(), set(), []
    rows = git("diff", "--name-status", "-M", before, after).splitlines()
    for row in rows:
        parts = row.split("\t")
        status = parts[0][0]
        if status == "R":
            changes = [("D", parts[1]), ("A", parts[2])]
        else:
            changes = [(status, parts[1])]
        for st, path in changes:
            folder = path.split("/", 1)[0]
            if folder in COLLECTIONS and path.endswith((".md", ".html")):
                old_fm = front_matter(file_at(before, path)) if st != "A" else None
                new_fm = front_matter(file_at(after, path)) if st != "D" else None
                was = old_fm is not None and is_live(old_fm)
                now = new_fm is not None and is_live(new_fm)
                listings = COLLECTIONS[folder][1]
                if now:
                    live.add(collection_url(path, new_fm))
                    if not was:
                        live.update(listings)  # newly published
                if was and not now:
                    removed.add(collection_url(path, old_fm))  # deleted or unpublished
                    live.update(listings)
                if was and now and collection_url(path, old_fm) != collection_url(path, new_fm):
                    removed.add(collection_url(path, old_fm))
                if not was and not now:
                    notes.append(f"skipped draft: {path}")
            elif "/" not in path and path.endswith(".html"):
                fm = front_matter(file_at(after if st != "D" else before, path))
                url = page_url(path, fm)
                if url and url not in NEVER_SUBMIT:
                    (removed if st == "D" else live).add(url)
            elif path.startswith("assets/images/movies/"):
                live.add("/movies/" + path.split("/")[3] + "/")
            elif path.startswith("assets/images/shorts/"):
                live.add("/did-you-know/" + path.rsplit("/", 1)[1].rsplit(".", 1)[0] + "/")
            else:
                notes.append(f"not a page, ignored: {path}")
    live -= removed
    return live, removed, notes


def http_status(url):
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "EveningReel-IndexNow/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def gh_api(path):
    repo, token = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GITHUB_TOKEN")
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def contains(newer, sha):
    """True if commit `newer` includes commit `sha` (same commit or later)."""
    if newer == sha:
        return True
    try:
        return gh_api(f"compare/{sha}...{newer}").get("status") in ("ahead", "identical")
    except Exception:
        return False


def wait_for_deploy(sha):
    """Wait for a successful 'pages build and deployment' run on main that
    includes this commit. If GitHub skipped this commit because a newer push
    arrived, a successful run for the newer commit also counts, since it
    publishes these changes too."""
    log(f"Waiting for GitHub Pages to publish {sha[:7]}...")
    deadline = time.time() + 25 * 60
    checked = set()
    while time.time() < deadline:
        try:
            runs = gh_api("actions/runs?branch=main&event=dynamic&per_page=30").get("workflow_runs", [])
        except Exception as e:
            log(f"  could not read Pages runs ({e}), retrying")
            time.sleep(30)
            continue
        pages = [r for r in runs if r.get("name") == "pages build and deployment"]
        for r in pages:
            if r.get("status") != "completed" or r.get("conclusion") != "success":
                continue
            head = r["head_sha"]
            if head in checked:
                continue
            if contains(head, sha):
                log(f"Pages deployment succeeded for {head[:7]} ({r.get('html_url')}).")
                time.sleep(90)  # let the CDN catch up
                return True
            checked.add(head)
        mine = [r for r in pages if r["head_sha"] == sha and r.get("status") == "completed"]
        if mine and mine[0].get("conclusion") == "failure":
            log("  Pages build for this commit failed; waiting in case a later push fixes it")
        time.sleep(30)
    return False


def submit(urls):
    """Send the list, retrying on rate limits or server errors."""
    for attempt in range(4):
        code, text = submit_once(urls)
        if code not in (429, 500, 502, 503, 504, 0):
            return code, text
        wait = 60 * (attempt + 1)
        log(f"  IndexNow answered {code}, retrying in {wait}s")
        time.sleep(wait)
    return code, text


def submit_once(urls):
    body = json.dumps(
        {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": urls}
    ).encode()
    req = urllib.request.Request(
        ENDPOINT, data=body, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, ""
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="ignore")[:300]
    except Exception as e:
        return 0, str(e)


def main():
    dry = os.environ.get("DRY_RUN", "false").lower() == "true"
    manual = os.environ.get("MANUAL_URLS", "").split()
    before, after = os.environ.get("BEFORE", ""), os.environ.get("AFTER", "HEAD")

    if manual:
        live = {u.replace(SITE, "") or "/" for u in manual}
        removed, notes = set(), []
    elif not before or set(before) == {"0"}:
        log("No previous commit to compare with (first push or forced push). Nothing to submit.")
        return
    else:
        live, removed, notes = changed_urls(before, after)
    for n in notes:
        log("  " + n)
    if not live and not removed:
        log("No page changes in this push. Nothing to submit.")
        return

    if not dry and not manual:
        if not wait_for_deploy(after):
            sys.exit("No successful Pages deployment includes this push after 25 minutes. "
                     "Nothing was submitted. Re-run this job once the site is published.")

    final = []
    for path in sorted(live):
        url = SITE + path
        code = 200 if dry else http_status(url)
        if code == 200:
            final.append(url)
            log(f"  changed/new  {url}")
        else:
            log(f"  SKIPPED      {url} (returned {code}, expected 200)")
    for path in sorted(removed):
        url = SITE + path
        code = 404 if dry else http_status(url)
        if code in (404, 410):
            final.append(url)
            log(f"  removed      {url}")
        else:
            log(f"  SKIPPED      {url} (returned {code}, expected 404)")

    if not final:
        log("Nothing left to submit after checks.")
        return
    if dry:
        log(f"Dry run: would submit {len(final)} URL(s).")
        return

    if http_status(KEY_LOCATION) != 200:
        sys.exit(f"Key file is not live at {KEY_LOCATION}. Nothing was submitted.")

    code, text = submit(final)
    meaning = {200: "accepted", 202: "received, key check pending", 400: "bad request",
               403: "key not valid", 422: "URLs do not match the host or key",
               429: "too many requests"}.get(code, "unexpected response")
    log(f"IndexNow answered {code} ({meaning}) for {len(final)} URL(s). {text}")
    if code not in (200, 202):
        sys.exit("Submission failed. Re-run this job from the Actions tab to send the same URLs again.")


if __name__ == "__main__":
    main()
