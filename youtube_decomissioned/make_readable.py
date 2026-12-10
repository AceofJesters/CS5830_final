import ast
import json
import pandas as pd


def text_of(node):
    """Handle {'simpleText': ...} and {'runs': [{'text': ...}]} shapes."""
    if not node:
        return None
    if isinstance(node, str):
        return node
    if "simpleText" in node:
        return node["simpleText"]
    return "".join(run.get("text", "") for run in node.get("runs", []))


def trim_to_braces(s):
    """Drop anything before the first { or after the last }."""
    start, end = s.find("{"), s.rfind("}")
    return s[start:end + 1] if start != -1 and end > start else s


def try_parse(line):
    """Try several strategies; return a dict/list or None."""
    line = line.strip()
    if not line:
        return None

    candidates = [
        lambda s: json.loads(s),                                   # already valid JSON
        lambda s: json.loads(trim_to_braces(s)),                   # stray quotes / junk around it
        lambda s: json.loads(json.loads(s)),                       # JSON string containing JSON
        lambda s: json.loads(                                      # your original cleanup chain
            trim_to_braces(
                s.replace("\\'", "'")
                 .replace("\\\\u", "\\u")
                 .replace("\\\\n", "\\n")
            )
        ),
        lambda s: json.loads(trim_to_braces(ast.literal_eval(s))), # Python-style quoted string
        lambda s: ast.literal_eval(trim_to_braces(s)),             # Python dict repr
    ]

    for attempt in candidates:
        try:
            result = attempt(line)
            if isinstance(result, (dict, list)):
                return result
        except (ValueError, SyntaxError, TypeError, json.JSONDecodeError):
            continue
    return None


def extract_results(data):
    """Find the list of result items regardless of wrapper shape."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("results", "items", "videos"):
            if isinstance(data.get(key), list):
                return data[key]
        if "videoId" in data:      # the line is a single result
            return [data]
    return []


rows, failed = [], []

with open("output.txt", "r", encoding="utf-8") as f:
    for line_no, line in enumerate(f, start=1):
        if not line.strip():
            continue
        data = try_parse(line)
        if data is None:
            failed.append(line_no)
            continue
        for r in extract_results(data):
            if not isinstance(r, dict) or "videoId" not in r:   # skip ads, playlists, shelves
                continue
            rows.append({
                "id": r["videoId"],
                "title": text_of(r.get("title")),
                "channel": text_of(r.get("ownerText")),
                "views": text_of(r.get("viewCountText")),
                "length": text_of(r.get("lengthText")),
                "source_line": line_no,
            })

df = pd.DataFrame(rows).drop_duplicates(subset="id", keep="first")
df.to_csv("youtube_results.csv", index=False, encoding="utf-8-sig")

print(f"Parsed {len(df)} unique videos from {line_no} lines")
if failed:
    print(f"Could not parse lines: {failed}")