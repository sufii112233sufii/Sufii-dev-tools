"""Convert and clean CSV / JSON data.

Cleaning options: trim whitespace, drop empty rows, drop duplicate rows,
normalize header names to snake_case. Numbers are kept as text in CSV;
JSON output converts numeric-looking values to numbers.
"""
import argparse
import csv
import io
import json
import re
import sys


def clean_header(name):
    name = re.sub(r"[^0-9a-zA-Z]+", "_", str(name).strip().lower()).strip("_")
    return name or "column"


def clean_rows(rows, trim=True, drop_empty=True, dedupe=True, snake_headers=True):
    """rows: list of dicts. Returns cleaned list of dicts."""
    out, seen = [], set()
    for row in rows:
        cleaned = {}
        for key, value in row.items():
            k = clean_header(key) if snake_headers else str(key)
            v = value.strip() if (trim and isinstance(value, str)) else value
            cleaned[k] = v
        if drop_empty and all(v in ("", None) for v in cleaned.values()):
            continue
        marker = tuple(sorted((k, str(v)) for k, v in cleaned.items()))
        if dedupe and marker in seen:
            continue
        seen.add(marker)
        out.append(cleaned)
    return out


def maybe_number(value):
    if isinstance(value, str):
        v = value.strip()
        try:
            return int(v)
        except ValueError:
            try:
                return float(v)
            except ValueError:
                return value
    return value


def csv_to_rows(text):
    reader = csv.DictReader(io.StringIO(text))
    return list(reader)


def rows_to_csv(rows):
    if not rows:
        return ""
    fields = list(rows[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def rows_to_json(rows, numbers=True):
    if numbers:
        rows = [{k: maybe_number(v) for k, v in r.items()} for r in rows]
    return json.dumps(rows, ensure_ascii=False, indent=2) + "\n"


def json_to_rows(text):
    data = json.loads(text)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or not all(isinstance(d, dict) for d in data):
        raise ValueError("JSON must be a list of objects (or one object)")
    return [{k: ("" if v is None else v) for k, v in d.items()} for d in data]


def convert(text, to, clean=True):
    """Auto-detect input (JSON if it starts with [ or {, else CSV)."""
    stripped = text.lstrip()
    rows = json_to_rows(text) if stripped[:1] in "[{" else csv_to_rows(text)
    if clean:
        rows = clean_rows(rows)
    return rows_to_json(rows) if to == "json" else rows_to_csv(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="sufii-data", description=__doc__)
    parser.add_argument("input", nargs="?", default="-", help="input file, or - for stdin")
    parser.add_argument("--to", choices=["json", "csv"], required=True)
    parser.add_argument("--output", help="output file (default: stdout)")
    parser.add_argument("--no-clean", action="store_true", help="skip cleaning")
    args = parser.parse_args(argv)

    text = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
    try:
        result = convert(text, args.to, clean=not args.no_clean)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"Could not parse input: {e}", file=sys.stderr)
        return 2
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"Wrote {args.output}")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
