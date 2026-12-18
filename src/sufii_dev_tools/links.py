"""Check whether websites/links are up: status code and response time.

Uses only the standard library. A link is "up" when the server answers
with a status below 400 (redirects are followed by default).
"""
import argparse
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

USER_AGENT = "sufii-links/0.1 (+https://github.com/sufii112233sufii/sufii-dev-tools)"


def normalize(url):
    url = url.strip()
    if url and "://" not in url:
        url = "https://" + url
    return url


def check_url(url, timeout=10):
    """Return dict: url, ok, status (int or None), ms, error (str or None)."""
    url = normalize(url)
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            resp.read(1024)
        return {"url": url, "ok": status < 400, "status": status,
                "ms": int((time.monotonic() - start) * 1000), "error": None}
    except urllib.error.HTTPError as e:
        return {"url": url, "ok": e.code < 400, "status": e.code,
                "ms": int((time.monotonic() - start) * 1000), "error": None}
    except Exception as e:  # DNS, timeout, TLS, refused...
        return {"url": url, "ok": False, "status": None,
                "ms": int((time.monotonic() - start) * 1000), "error": str(e)}


def check_many(urls, timeout=10, workers=8):
    urls = [normalize(u) for u in urls if u.strip() and not u.strip().startswith("#")]
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return list(pool.map(lambda u: check_url(u, timeout), urls))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="sufii-links", description=__doc__)
    parser.add_argument("urls", nargs="*", help="URLs to check")
    parser.add_argument("--file", help="text file with one URL per line")
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)

    urls = list(args.urls)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            urls += f.read().splitlines()
    if not urls:
        parser.error("give at least one URL or --file")

    results = check_many(urls, timeout=args.timeout, workers=args.workers)
    down = 0
    for r in results:
        if r["ok"]:
            print(f"UP    {r['status']}  {r['ms']:>5} ms  {r['url']}")
        else:
            down += 1
            detail = r["status"] if r["status"] else r["error"]
            print(f"DOWN  {detail}  {r['ms']:>5} ms  {r['url']}")
    print(f"\n{len(results) - down}/{len(results)} up")
    return 1 if down else 0


if __name__ == "__main__":
    raise SystemExit(main())
