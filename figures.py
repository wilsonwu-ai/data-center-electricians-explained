"""Render the page's figures from data/site_spec.json into templates/figures/*.html (static HTML and CSS, no JS).

    python3 figures.py

Every number in a figure comes from site_spec.json, and every figure caption lists the ids behind it, written as
[F12] so build.py turns them into links to the Sources list. Figures stay readable without JavaScript.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = json.loads((ROOT / "data" / "site_spec.json").read_text())
OUT = ROOT / "templates" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
e = html.escape


def ids_str(ids) -> str:
    ids = [i for i in (ids or []) if re.fullmatch(r"[FPT]\d{1,3}", str(i))]
    return f" [{', '.join(dict.fromkeys(ids))}]" if ids else ""


def fig(name: str, title: str, inner: str, caption: str, ids) -> None:
    (OUT / f"{name}.html").write_text(
        f'<figure class="fig" id="{name}">\n<p class="fig-title">{e(title)}</p>\n{inner}\n'
        f"<figcaption>{e(caption)}{ids_str(ids)}</figcaption>\n</figure>\n")


def two_jobs() -> None:
    tj = SPEC.get("two_jobs") or {}
    cards, ids = [], []
    for key, cls in (("build", ""), ("run", " copper")):
        c = tj.get(key)
        if not c:
            continue
        pts = "".join(f"<li>{e(p)}</li>" for p in c.get("points", []))
        cards.append(f'<div class="card{cls}"><h4>{e(c.get("title", key))}</h4><p><b>Employer:</b> {e(c.get("employer", ""))}</p><ul>{pts}</ul></div>')
        ids += c.get("ids", [])
    fig("fig-two-jobs", "Two jobs, one trade: building a data center vs running one", f'<div class="cards">{"".join(cards)}</div>',
        "Building is project work for an electrical contractor; running is a full-time job for the owner, a data center landlord or a facilities manager.", ids)


def path() -> None:
    steps = SPEC.get("path_steps") or []
    ids = [i for s in steps for i in s.get("ids", [])]
    cells = "".join(f'<div class="tl-step"><b>{e(s["label"])}</b><span class="tl-when">{e(s.get("when", ""))}</span><br>{e(s.get("detail", ""))}</div>' for s in steps)
    fig("fig-path", "The path in, from first day to master electrician", f'<div class="timeline" style="--steps:{max(1, len(steps))}">{cells}</div>',
        "Typical sequence; hours, years and license rules differ by program and by state.", ids)


def cert_stack() -> None:
    layers = SPEC.get("cert_stack") or []
    ids = [i for l in layers for i in l.get("ids", [])]
    rows = "".join(f'<div class="stack-layer"><span class="stack-n">{len(layers) - k}</span><b>{e(l["layer"])}</b>{e(l.get("items", ""))}'
                   f'{"<br><small>" + e(l["note"]) + "</small>" if l.get("note") else ""}</div>' for k, l in enumerate(layers))
    fig("fig-cert-stack", "The certificate stack: what sits on top of the license", f'<div class="stack">{rows}</div>',
        "Read from the bottom (1) up: what the law requires, then what sites and owners ask for, then what specialists add.", ids)


def bars(name: str, title: str, rows, label_key: str, value_key: str, fmt, caption: str, id_key="id", tag_key=None) -> None:
    """Single-series horizontal bars (one colour), value at the tip in text ink, a hover and keyboard readout per bar,
    and a table view. Widths top out at 78% of the track so the end label always fits outside the bar."""
    rows = [r for r in rows if isinstance(r.get(value_key), (int, float))]
    if not rows:
        return
    top = max(r[value_key] for r in rows) or 1
    out, ids, trs = [], [], []
    for r in rows:
        w = 78 * r[value_key] / top
        val = fmt(r)
        tag = ""
        word = ""
        if tag_key and r.get(tag_key):
            t = r[tag_key]
            cls = {"ok": "ok", "mixed": "mixed", "no": "no"}.get(t, "")
            word = {"ok": "holds up", "mixed": "partly", "no": "not supported"}.get(t, "not checked")
            tag = f' <span class="tag {cls}">{word}</span>'
        rid = r.get(id_key) or ""
        tip = f'<span class="tip" aria-hidden="true"><b>{e(val)}</b> {e(str(r[label_key]))}{" (" + e(word) + ")" if word else ""}{" · source " + e(rid) if rid else ""}</span>'
        aria = f'{r[label_key]}: {val}' + (f', {word}' if word else '')
        out.append(f'<div class="bar-row" tabindex="0" aria-label="{e(aria)}"><div class="bar-label">{e(str(r[label_key]))}{tag}</div><div class="bar-track">'
                   f'<div class="bar-fill" style="width:{w:.1f}%"></div><span class="bar-val" style="left:calc({w:.1f}% + 6px)">{e(val)}</span>{tip}</div></div>')
        trs.append(f"<tr><td>{e(str(r[label_key]))}</td><td>{e(val)}</td>{'<td>' + e(word) + '</td>' if tag_key else ''}<td>{'[' + rid + ']' if rid else ''}</td></tr>")
        ids += [rid] if rid else []
    head = "<tr><th>Item</th><th>Value</th>" + ("<th>Verdict</th>" if tag_key else "") + "<th>Source</th></tr>"
    table = f'<details class="tableview"><summary>Show as a table</summary><table><thead>{head}</thead><tbody>{"".join(trs)}</tbody></table></details>'
    fig(name, title, f'<div class="bars">{"".join(out)}</div>\n{table}', caption, ids)


def pay() -> None:
    rows = sorted(SPEC.get("pay_by_metro") or [], key=lambda r: -(r.get("value") or 0))
    if not rows:
        return
    unit = rows[0].get("unit", "")
    measure = rows[0].get("measure", "")
    period = rows[0].get("period", "")

    def f(r):
        v = r["value"]
        return f"${v:,.2f}" if v < 1000 else f"${v:,.0f}"
    bars("fig-pay", f"Electrician pay in data center metro areas, with Massachusetts for comparison ({measure}, {period})", rows, "metro", "value", f,
         f"BLS Occupational Employment and Wage Statistics, {period}: the annual mean wage of all electricians in each metropolitan area, "
         "read through the BLS data service; Massachusetts is statewide.")


def pay_ladder() -> None:
    rows = SPEC.get("pay_ladder") or []
    if not rows:
        return
    ids = [r.get("id") for r in rows if r.get("id")]
    items = "".join(f'<div class="tl-step"><b>{e(r["stage"])}</b><span class="tl-when">{e(r.get("pay", ""))}</span><br>{e(r.get("detail", ""))}</div>' for r in rows)
    fig("fig-pay-ladder", "Pay as each source states it, from first year to operations", f'<div class="timeline" style="--steps:{max(1, len(rows))}">{items}</div>',
        "Each step is quoted in its source's own unit (hourly, weekly or yearly); they are not converted to one another.", ids)


def tiktok() -> None:
    rows = sorted(SPEC.get("tiktok") or [], key=lambda r: -(r.get("count") or 0))
    bars("fig-tiktok", "What the 26 saved TikTok videos talk about", rows, "label", "count",
         lambda r: f'{r["count"]} of {r.get("of", 26)}', "Counted from transcripts of 26 videos saved in a TikTok collection; tags show how each theme held up against the data on this page.",
         id_key="t_id", tag_key="verdict")


def transfer() -> None:
    rows = SPEC.get("transfer") or []
    ids = [i for r in rows for i in r.get("ids", [])]
    cards = "".join(f'<div class="card teal"><h4>{e(r["role"])}</h4><p><b>Pay:</b> {e(r.get("pay", "not found"))}</p><p><b>Gap to close:</b> {e(r.get("gap", ""))}</p></div>' for r in rows)
    fig("fig-transfer", "Where a data center electrician's skills transfer", f'<div class="cards">{cards}</div>',
        "Pay is the US median for the matching occupation in May 2025, from BLS, unless the card says otherwise.", ids)


def employers() -> None:
    rows = SPEC.get("employers") or []
    ids = [i for r in rows for i in r.get("ids", [])]
    ncol = len(rows) if len(rows) <= 5 else (len(rows) + 1) // 2
    cols = "".join(f'<div class="card{" copper" if k % 2 else ""}"><h4>{e(r["phase"])}</h4><p>{e(r.get("who", ""))}</p>'
                   f'<p class="legend">{e(", ".join(r.get("examples", [])))}</p></div>' for k, r in enumerate(rows))
    fig("fig-employers", "Who employs electricians across a data center's life", f'<div class="flow" style="--cols:{ncol}">{cols}</div>',
        "Examples are companies with a public source tying them to data center work; see the table below for the evidence.", ids)


def churn() -> None:
    rows = SPEC.get("churn") or []
    ids = [r.get("id") for r in rows if r.get("id")]
    cards = "".join(f'<div class="card gray"><h4>{e(r["metric"])}</h4><p style="font-size:24px;font-weight:700;color:var(--w-navy);margin:2px 0">{e(str(r.get("value", "")))}</p>'
                    f'<p>{e(r.get("population", ""))}, {e(r.get("period", ""))}</p><p class="legend">{e(r.get("definition", ""))}</p></div>' for r in rows)
    fig("fig-churn", f"Churn, measured {len(rows)} different ways", f'<div class="cards">{cards}</div>',
        "Each card measures something different; they are not comparable with each other.", ids)


for fn in (two_jobs, path, cert_stack, pay, pay_ladder, tiktok, transfer, employers, churn):
    fn()
print("figures:", sorted(p.name for p in OUT.glob("*.html")))
