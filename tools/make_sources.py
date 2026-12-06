"""Build the public source list and fact table from the private ledger and the TikTok theme counts.

    python3 tools/make_sources.py <private research dir> <private tiktok dir>

Writes data/sources.json (id, source_name, published, source_url, status: what build.py prints in Sources) and
data/facts_public.json (id, claim, number, as_of, geography, source, url, status; no page quotes are republished).
T ids carry no URL: they come from the author's own review of saved videos, and creators are never named.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_BY_HOST = {"www.cnbc.com": "CNBC"}  # source lines name the outlet, not private people quoted in a story
T_SOURCE = ("Author's review of 26 videos saved in a TikTok collection (transcripts from Whisper, "
            "or from TikTok's own captions where Whisper failed a check)")


def clean_name(name: str, url: str) -> str:
    from urllib.parse import urlparse
    return NAME_BY_HOST.get(urlparse(url).netloc, name)


def main() -> int:
    research, tiktok = Path(sys.argv[1]), Path(sys.argv[2])
    led = json.loads((research / "ledger.json").read_text())
    rows, facts = [], []
    for r in led["facts"]:
        if not r.get("fid"):
            continue
        rows.append({"id": r["fid"], "source_name": clean_name(r["source_name"], r["source_url"]), "published": r.get("published", ""),
                     "as_of": r.get("as_of", ""), "source_url": r["source_url"], "status": r["final"]})
        facts.append({"id": r["fid"], "claim": r["claim"], "number": r.get("number", ""), "as_of": r.get("as_of", ""),
                      "geography": r.get("geography", ""), "source": clean_name(r["source_name"], r["source_url"]), "url": r["source_url"], "status": r["final"]})
    for p in led["pre"]:
        rows.append({"id": p["id"], "source_name": p["source_name"], "published": p.get("published", ""),
                     "as_of": p.get("as_of", ""), "source_url": p.get("source_url", ""), "status": "PRE-VERIFIED"})
        facts.append({"id": p["id"], "claim": p["claim"], "number": p.get("number", ""), "as_of": p.get("as_of", ""),
                      "geography": "", "source": p["source_name"], "url": p.get("source_url", ""), "status": "PRE-VERIFIED"})
    for line in (tiktok / "tiktok_themes.md").read_text().splitlines():
        m = re.match(r"^(T\d+) \| (.+)$", line)
        if m:
            rows.append({"id": m.group(1), "source_name": T_SOURCE,
                         "published": "6 December 2026", "as_of": "", "source_url": "", "status": "AUTHOR-COUNT"})
            facts.append({"id": m.group(1), "claim": m.group(2), "number": "", "as_of": "December 2026", "geography": "",
                          "source": "Author's review of 26 saved TikTok videos", "url": "", "status": "AUTHOR-COUNT"})
    mpath = research / "method.json"
    for r in (json.loads(mpath.read_text()) if mpath.exists() else []):
        rows.append({"id": r["id"], "source_name": "Research log for this page, counted by code (data/method.json in the repository)",
                     "published": "6 December 2026", "as_of": "", "source_url": "", "status": "METHOD"})
        facts.append({"id": r["id"], "claim": r["claim"], "number": r.get("number", ""), "as_of": "6 December 2026", "geography": "",
                      "source": "Research log for this page", "url": "", "status": "METHOD"})
    def nodash(o):
        if isinstance(o, str):
            return o.replace(" \u2014 ", ", ").replace("\u2014", ", ").replace("\u2013", "-")
        if isinstance(o, list):
            return [nodash(x) for x in o]
        if isinstance(o, dict):
            return {k: nodash(v) for k, v in o.items()}
        return o
    rows, facts = nodash(rows), nodash(facts)
    (ROOT / "data").mkdir(exist_ok=True)
    if mpath.exists():
        (ROOT / "data" / "method.json").write_text(mpath.read_text())
    (ROOT / "data" / "sources.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    (ROOT / "data" / "facts_public.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False))
    print(f"sources={len(rows)} (F {sum(r['id'].startswith('F') for r in rows)}, P {sum(r['id'].startswith('P') for r in rows)}, "
          f"T {sum(r['id'].startswith('T') for r in rows)}, M {sum(r['id'].startswith('M') for r in rows)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
