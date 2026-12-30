#!/usr/bin/env python3
"""Rebuild Issue 42 audit pages from issues/issue-042/source.

Matches the Signal & Noise audit-snapshot design system, chat-bubble EDR,
derived index count, and strict hash / privacy / link / idempotency checks.

    python3 issues/issue-042/build.py
    python3 issues/issue-042/build.py --check
"""

from __future__ import annotations

import hashlib
import html
import json
import posixpath
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
SOURCE = ROOT / "source"
ISSUES_INDEX = REPO / "issues" / "index.html"

AUTHOR_HASH = "74d76d443a6edc7b202994c7d68db94b1fbd118b6b57fdc8ccb300a207772e51"
MACHINE_HASH = "4c344dfd903c14bf926002267f398f8009094454c4e6188dc771275b01487fa0"
SOURCE_MATERIAL_HASH = "ba0951dbaf8ee89852d27394f8cc4be4b77954d841eec953fbef587e85ff575e"
COST_TOTAL = Decimal("2.7809195")
AUDIT_COST = "0.0245945"

AUTHOR_WEB = "https://www.signalandnoise.email/p/why-ai-is-gta-6-for-geezers/"
MACHINE_WEB = "https://www.signalandnoise.email/p/the-end-of-the-favor/"
SOURCE_WEB = "https://www.signalandnoise.email/p/issue-042-source-material/"
AUTHOR_AUDIO = "https://open.spotify.com/episode/6os4DHI62d5lh7e1c0rz4o"
MACHINE_AUDIO = "https://open.spotify.com/episode/68bNd2CfZL0c3eTW0LDRsl"
CSS_V = hashlib.sha256((REPO / "assets" / "styles.css").read_bytes()).hexdigest()[:8]
JS_V = hashlib.sha256((REPO / "assets" / "site.js").read_bytes()).hexdigest()[:8]
EDR_CSS_V = hashlib.sha256((REPO / "issues" / "edr-chat.css").read_bytes()).hexdigest()[:8]

AUTHOR_TITLE = 'Why AI Is "GTA 6" for Geezers'
AUTHOR_DEK = "Forget twitch reflexes and pixelated mayhem. Generative AI has accidentally built the first open-world playground where decades of lived experience are the winning cheat code."
MACHINE_TITLE = "The End of the Favor"
MACHINE_DEK = "By making it unnecessary for the old and the young to ask each other for anything, AI will turn later life into a test of who is wanted rather than who is needed."
QUESTIONS = (
    "Setting aside healthcare, accessibility, and scams, what will AI's most consequential impact be on how people experience aging and the second half of life?",
)

STATUS = (
    "Issue 42 disposition (December 19, 2026): Both final freezes passed the independent Ethical Floor "
    "check by GPT-6.2 Sol (low) on the first pass (FLOOR count: 0 on both legs). All ARGUMENT, SCOPE, and "
    "HYGIENE critiques live on these audit pages; both essays ship byte-identical to their final freezes "
    "with no corrective note above either essay."
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def read_src(rel: str) -> str:
    return (SOURCE / rel).read_text(encoding="utf-8")


def words(text: str) -> int:
    return len(text.split())


def verify_sources() -> None:
    checks = {
        "essays/author-essay-FROZEN.md": AUTHOR_HASH,
        "essays/machine-essay-FROZEN.md": MACHINE_HASH,
        "essays/source-material-PUBLIC.md": SOURCE_MATERIAL_HASH,
    }
    for rel, expect in checks.items():
        got = sha256(SOURCE / rel)
        if got != expect:
            raise SystemExit(f"frozen hash changed for {rel}: {got}")
    costs = json.loads(read_src("metadata/costs.json"))
    total = sum(Decimal(run["actual_api_reported_usd"]) for run in costs["runs"])
    if total != COST_TOTAL or Decimal(costs["actual_api_reported_total"]) != COST_TOTAL:
        raise SystemExit(f"cost ledger {total} != {COST_TOTAL}")


def public_href(source_rel: str, page_dir: str) -> str:
    target = posixpath.join("source", source_rel)
    return posixpath.relpath(target, page_dir or ".")


def resolve_source_link(href: str, source_file: str) -> str | None:
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return None
    joined = posixpath.normpath(posixpath.join(posixpath.dirname(source_file), href))
    if joined.startswith("../"):
        raise SystemExit(f"link escapes source tree: {href} from {source_file}")
    return joined


def rewrite_href(href: str, source_file: str, page_dir: str) -> str:
    resolved = resolve_source_link(href, source_file)
    if resolved is None:
        return href
    return public_href(resolved, page_dir)


def autolink_plain(text: str) -> str:
    parts: list[str] = []
    pos = 0
    for match in re.finditer(r"https?://[^\s<>]+", text):
        parts.append(html.escape(text[pos : match.start()], quote=False))
        raw = match.group(0)
        href = raw.rstrip(".,;:)")
        tail = raw[len(href) :]
        parts.append(
            f'<a href="{html.escape(href, quote=True)}">{html.escape(href, quote=False)}</a>'
            f"{html.escape(tail, quote=False)}"
        )
        pos = match.end()
    parts.append(html.escape(text[pos:], quote=False))
    return "".join(parts)


def render_inline(text: str, source_file: str, page_dir: str) -> str:
    out: list[str] = []
    i = 0
    while i < len(text):
        if text.startswith("**", i):
            j = text.find("**", i + 2)
            if j != -1:
                out.append("<strong>" + render_inline(text[i + 2 : j], source_file, page_dir) + "</strong>")
                i = j + 2
                continue
        if text.startswith("`", i):
            j = text.find("`", i + 1)
            if j != -1:
                out.append("<code>" + html.escape(text[i + 1 : j], quote=False) + "</code>")
                i = j + 1
                continue
        if text.startswith("[", i):
            match = re.match(r"\[([^\]]+)\]\(([^)\s]+)\)", text[i:])
            if match:
                label = render_inline(match.group(1), source_file, page_dir)
                href = rewrite_href(match.group(2), source_file, page_dir)
                out.append(f'<a href="{html.escape(href, quote=True)}">{label}</a>')
                i += match.end()
                continue
        if text[i] == "*":
            j = text.find("*", i + 1)
            if j != -1 and "\n" not in text[i + 1 : j]:
                out.append("<em>" + render_inline(text[i + 1 : j], source_file, page_dir) + "</em>")
                i = j + 1
                continue
        n = i + 1
        while n < len(text) and text[n] not in "*`[":
            n += 1
        out.append(autolink_plain(text[i:n]))
        i = n
    return "".join(out)


def slug(text: str) -> str:
    plain = re.sub(r"[*_`]", "", text)
    plain = re.sub(r"[^a-zA-Z0-9]+", "-", plain).strip("-").lower()
    return plain[:72] or "section"


def is_table_sep(line: str) -> bool:
    return bool(re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", line))


def split_cells(line: str) -> list[str]:
    raw = line.strip()
    if raw.startswith("|"):
        raw = raw[1:]
    if raw.endswith("|"):
        raw = raw[:-1]
    return [cell.strip() for cell in raw.split("|")]


def _block_start(line: str) -> bool:
    return bool(
        re.match(r"^(#{1,6})\s+", line)
        or line.lstrip().startswith("|")
        or re.match(r"^\s*>\s?", line)
        or re.match(r"^\s*[-*]\s+", line)
        or re.match(r"^\s*\d+\.\s+", line)
        or re.match(r"^ {0,3}(-{3,}|\*{3,}|_{3,})\s*$", line)
    )


def _collect_list(lines: list[str], i: int, pattern: str) -> tuple[int, list[str]]:
    items: list[str] = []
    while i < len(lines):
        if re.match(pattern, lines[i]):
            items.append(re.sub(pattern, "", lines[i]).strip())
            i += 1
            continue
        if not lines[i].strip():
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and re.match(pattern, lines[j]):
                i = j
                continue
        break
    return i, items


def render_md(text: str, source_file: str, page_dir: str, id_prefix: str) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    blocks: list[str] = []
    i = 0
    seen: dict[str, int] = {}

    def heading_id(title: str) -> str:
        base = f"{id_prefix}-{slug(title)}" if id_prefix else slug(title)
        n = seen.get(base, 0)
        seen[base] = n + 1
        return base if n == 0 else f"{base}-{n+1}"

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if re.match(r"^ {0,3}(-{3,}|\*{3,}|_{3,})\s*$", line):
            blocks.append("<hr>")
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if heading:
            level = min(len(heading.group(1)), 4)
            title = heading.group(2).strip()
            hid = heading_id(title)
            blocks.append(f'<h{level} id="{hid}">{render_inline(title, source_file, page_dir)}</h{level}>')
            i += 1
            continue
        if line.lstrip().startswith("|"):
            rows: list[str] = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            body_rows = [row for row in rows if not is_table_sep(row)]
            if not body_rows:
                continue
            head = split_cells(body_rows[0])
            html_rows = [
                "<thead><tr>"
                + "".join(f"<th>{render_inline(cell, source_file, page_dir)}</th>" for cell in head)
                + "</tr></thead>"
            ]
            body = [
                "<tr>" + "".join(f"<td>{render_inline(cell, source_file, page_dir)}</td>" for cell in split_cells(row)) + "</tr>"
                for row in body_rows[1:]
            ]
            html_rows.append("<tbody>" + "".join(body) + "</tbody>")
            blocks.append('<div class="table-scroll"><table>' + "".join(html_rows) + "</table></div>")
            continue
        if re.match(r"^\s*>\s?", line):
            quoted: list[str] = []
            while i < len(lines) and re.match(r"^\s*>\s?", lines[i]):
                quoted.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            blocks.append("<blockquote><p>" + render_inline(" ".join(p.strip() for p in quoted), source_file, page_dir) + "</p></blockquote>")
            continue
        if re.match(r"^\s*[-*]\s+", line) and not re.match(r"^\s*\*\S", line):
            i, items = _collect_list(lines, i, r"^\s*[-*]\s+")
            blocks.append("<ul>" + "".join(f"<li>{render_inline(item, source_file, page_dir)}</li>" for item in items) + "</ul>")
            continue
        if re.match(r"^\s*\d+\.\s+", line):
            i, items = _collect_list(lines, i, r"^\s*\d+\.\s+")
            blocks.append("<ol>" + "".join(f"<li>{render_inline(item, source_file, page_dir)}</li>" for item in items) + "</ol>")
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        blocks.append("<p>" + render_inline(" ".join(para), source_file, page_dir) + "</p>")
    return "\n".join(blocks)


def essay_body_html(rel: str, page_dir: str, skip_title: bool, skip_dek: bool) -> str:
    text = read_src(rel).replace("\r\n", "\n").strip("\n")
    lines = text.split("\n")
    idx = 0
    if skip_title and lines and lines[0].startswith("#"):
        idx = 1
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
    if skip_dek and idx < len(lines) and (
        (lines[idx].startswith("*") and lines[idx].endswith("*"))
        or lines[idx].startswith("> ")
    ):
        idx += 1
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
    return render_md("\n".join(lines[idx:]), rel, page_dir, "essay")


def prose_html(rel: str, page_dir: str) -> str:
    return render_md(read_src(rel), rel, page_dir, Path(rel).stem)


def cnav(page: str) -> str:
    def item(key: str, href: str, label: str) -> str:
        if key == page:
            return f'<span class="here" aria-current="page">{label}</span>'
        return f'<a href="{href}">{label}</a>'

    rel = {
        "author-audit": {"author-audit": "", "machine-essay": "machine-version/", "machine-audit": "machine-version/audit/", "development": "development/"},
        "machine-essay": {"author-audit": "../", "machine-essay": "", "machine-audit": "audit/", "development": "../development/"},
        "machine-audit": {"author-audit": "../../", "machine-essay": "../", "machine-audit": "", "development": "../../development/"},
        "development": {"author-audit": "../", "machine-essay": "../machine-version/", "machine-audit": "../machine-version/audit/", "development": ""},
    }[page]
    sep = " &middot; "
    author_items = [item("essay", AUTHOR_WEB, "The essay")]
    if AUTHOR_AUDIO:
        author_items.append(f'<a href="{AUTHOR_AUDIO}">Audio companion</a>')
    author_items.append(item("author-audit", rel["author-audit"], "The audit"))
    machine_items = [item("machine-web", MACHINE_WEB, "The essay")]
    if MACHINE_AUDIO:
        machine_items.append(f'<a href="{MACHINE_AUDIO}">Audio companion</a>')
    machine_items.append(item("machine-audit", rel["machine-audit"], "The audit"))
    return (
        f'<nav class="cnav {{klass}}" aria-label="Issue 42 companions"><dl>'
        f"<dt>The author&rsquo;s</dt><dd>{sep.join(author_items)}</dd>"
        f"<dt>The machine&rsquo;s</dt><dd>{sep.join(machine_items)}</dd>"
        f"<dt>Author&rsquo;s raw notes</dt><dd>{item('source', SOURCE_WEB, 'The notes')}</dd>"
        f"<dt>Both, verbatim</dt><dd>{item('development', rel['development'], 'The conversation behind this')}</dd>"
        f"</dl></nav>"
    )


def nav_top(page: str) -> str:
    return cnav(page).replace("{klass}", "top")


def nav_bottom(page: str) -> str:
    return cnav(page).replace("{klass}", "")


def audio_note_html() -> str:
    if AUTHOR_AUDIO and MACHINE_AUDIO:
        return (
            "<p><strong>Audio companions are published Spotify episodes.</strong> "
            f'<a href="{AUTHOR_AUDIO}">{html.escape(AUTHOR_TITLE)}</a> (7:17) and '
            f'<a href="{MACHINE_AUDIO}">{html.escape(MACHINE_TITLE)}</a> (6:27). '
            "Both narrations use xAI eve voice at ~1.0&times; natural speed, loudness-normalized.</p>"
        )
    return "<p><strong>Audio companions:</strong> Rendered in xAI <code>eve</code> voice at 1.0&times; natural speed (7:17 author, 6:27 machine); Spotify episode links pending publication.</p>"


CROSS_PICKS_BLOCK = """<div class="callout mint" id="cross-picks"><p><strong>Cross-Picks (Human vs. AI Taste Divergence).</strong> Each essay came from four isolated OpenRouter candidates (Claude Fable 5.2, GPT-6.3 Astra, Gemini 4 Neon, Muse Wonder). Remarkably, both editors named <strong>Muse Wonder</strong> as their cross-pick on opposite sides of the issue:</p>
<ul>
<li><strong>Author essay:</strong> The human author chose <strong>Gemini 4 Neon</strong> as the base and transplanted <strong>Muse Wonder&rsquo;s</strong> seven-paragraph grandfather, perspective-widening, and &ldquo;To be sure&rdquo; center block. Recorded before author selection, the AI editorial partner would have picked <strong>Muse Wonder</strong> (<em>AI Is GTA 6 for Geezers</em>) as the strongest single draft (<a href="development/#author-muse">read Muse&rsquo;s draft</a>).</li>
<li><strong>Machine essay:</strong> Three of four isolated models converged on disappearing intergenerational favors; the isolated Machine Essay editor anchored on <strong>Claude Fable 5.2</strong> (<em>The End of the Favor</em>, ~87% verbatim) and wove in mechanisms from <strong>GPT-6.3 Astra</strong> and <strong>Gemini 4 Neon</strong>. After locking the author essay, the human author reviewed all four raw machine runs and picked the sole contrarian candidate, <strong>Muse Wonder</strong> (<em>The Age of Starting Over</em>), noting it was closest in tone and optimism to their own essay (and ranking Neon, Fable, then Astra among the three converging drafts; <a href="development/#machine-muse">read Muse&rsquo;s draft</a>).</li>
</ul></div>"""

RULING_BLOCK = f"""<div class="callout coral" id="ruling"><p>{html.escape(STATUS)}</p>
<ul>
<li>Author freeze <code>author-essay-FROZEN.md</code>, sha256 <code>{AUTHOR_HASH}</code>. Gemini 4 Neon base + author-directed 7-paragraph transplant from Muse Wonder + author edits (Nov 19, 2026 GTA VI release update, em dashes &rarr; 0, cut self-projects detour, &ldquo;repeat some version of this,&rdquo; &ldquo;finally turn the tables&rdquo;).</li>
<li>Machine freeze <code>machine-essay-FROZEN.md</code>, sha256 <code>{MACHINE_HASH}</code>. Synthesis anchored on Claude Fable 5.2 (~87% verbatim) + targeted mechanisms from GPT-6.3 Astra and Gemini 4 Neon, edited by an isolated Gemini subagent with zero access to the author&rsquo;s raw notes or question brainstorm.</li>
<li>Official Stage C critic: GPT-6.2 Sol (<code>openai/gpt-6.2-sol</code>, reasoning <code>low</code>). Gemini did not self-audit its own editorial work.</li>
<li>Ethical Floor: 0 blocking defects on either final freeze. All ARGUMENT, SCOPE, and HYGIENE objections live here rather than above the essays.</li>
</ul>
<p>This is an editorial disposition. It does not certify that the essays are true.</p></div>"""


def site_header(depth: str, variant: str = "shell") -> str:
    skip = '<a class="skip-link" href="#main">Skip to content</a>\n  ' if variant == "shell" else ""
    return f"""{skip}<header class="sn-site-head sn-site-head--{variant}" data-sn-header="1">
  <div class="sn-head-inner">
    <div class="sn-head-row">
      <div class="sn-mastheads">
        <a class="sn-masthead" aria-current="page" href="https://www.signalandnoise.email/"><svg class="sn-mark" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="17.5" r="11.5" fill="none" stroke="#10283a" stroke-width="2.4"/><circle cx="16" cy="17.5" r="6.8" fill="#0e2738"/><circle cx="16" cy="6" r="3.1" fill="#f3ca79"/></svg>Signal &amp; Noise</a>
        <span class="sn-masthead-sep" aria-hidden="true">|</span>
        <a class="sn-masthead" href="https://www.signalandnoise.email/daily-state/">Daily State</a>
      </div>
      <nav class="sn-nav" aria-label="Signal &amp; Noise"><a href="https://www.signalandnoise.email/about/">About</a> <a href="https://www.signalandnoise.email/subscribe/">Follow</a></nav>
    </div>
  </div>
</header>"""


def site_footer(depth: str = "", variant: str = "shell") -> str:
    return f"""<footer class="sn-site-foot sn-site-foot--{variant}" data-sn-footer="1">
  <div class="sn-foot-inner">
    <p class="sn-foot-note">Signal &amp; Noise is written under the pen name Synthia Cipher. Public audit trail and companion records.</p>
    <p class="sn-foot-links"><a href="https://www.signalandnoise.email/">Signal &amp; Noise</a> · <a href="https://www.signalandnoise.email/daily-state/">Daily State</a> · <a href="https://www.signalandnoise.email/archive/">Archive</a> · <a href="https://www.signalandnoise.email/about/">About</a> · <a href="https://www.signalandnoise.email/subscribe/">Follow</a></p>
  </div>
</footer>"""


SRC_CSS = (
    ".src-legend{display:flex;flex-wrap:wrap;gap:.4rem 1.4rem;margin:0 0 1rem;padding:.7rem .9rem;border:1px solid rgba(0,0,0,.1);border-radius:8px;font-family:system-ui,sans-serif;font-size:.86rem}"
    ".src-legend p{margin:0}"
    ".src-key{display:inline-block;margin-right:.35rem;padding:.08rem .45rem;border-radius:3px;font-weight:700;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase}"
    ".src-key-h{background:#fbe9d0;color:#7a1f1f;border-left:3px solid #7a1f1f}"
    ".src-key-g{background:#e6ecf3;color:#3d4a5c;border-left:3px solid #3d4a5c}"
    ".src-mix{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65}"
    ".src-g{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.6;background:#f4f7fb;border-left:3px solid #3d4a5c;padding:.85rem 1rem;border-radius:0 6px 6px 0;margin:1rem 0}"
)


def source_material_html() -> str:
    text = read_src("essays/source-material-PUBLIC.md")
    ai_ref = read_src("essays/link-context-AI-VERIFIED.md")
    legend = (
        '<div class="src-legend" role="note" aria-label="Legend">'
        '<p><span class="src-key src-key-h">Author</span> Written by the author, without AI (original raw notes, verbatim).</p>'
        '<p><span class="src-key src-key-g">AI reference</span> Short link-verification note appended separately for offline drafting models.</p></div>'
    )
    return (
        legend
        + f'<div class="src-mix">{html.escape(text, quote=False)}</div>'
        + f'<p class="meta">{words(text)} words. Verbatim, typos kept. '
        + f"sha256 of the author&rsquo;s raw notes <code>{SOURCE_MATERIAL_HASH}</code>.</p>"
        + '<p><span class="src-key src-key-g">AI reference</span> Added by the AI editorial partner so offline OpenRouter models did not guess link contents:</p>'
        + f'<div class="src-g">{html.escape(ai_ref, quote=False)}</div>'
    )


def provenance_aside(prefix: str) -> str:
    qs = "".join(f'<p class="provenance-question">{html.escape(q)}</p>' for q in QUESTIONS)
    return (
        '<aside class="provenance" aria-label="Origin of this machine essay">'
        '<p class="provenance-label">The question given to the AI:</p>'
        f"{qs}"
        "<p>This question, in the author&rsquo;s own words, is the sole human input. "
        "An isolated Gemini subagent (never shown the author&rsquo;s raw notes, drafts, or pre-drafting brainstorm) designed an independent essay prompt, "
        f'ran four models in parallel (<a href="{prefix}development/#machine-question">Full prompt</a>; '
        f'<a href="{prefix}source/metadata/isolation.json">isolation record</a>), and anchored on Claude Fable 5.2 (~87% verbatim) with targeted mechanisms from GPT-6.3 Astra and Gemini 4 Neon.</p>'
        "</aside>"
    )


AUDIT_RECORD_INLINE_CSS = """    .issue-record-content h3,.issue-record-content h4{margin-top:1.6rem}
    .issue-record-content hr{border:0;border-top:1px solid rgba(0,0,0,.08);margin:1.6rem 0}
    .issue-record-content table{width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0}
    .issue-record-content th,.issue-record-content td{text-align:left;padding:.4rem .5rem;border-bottom:1px solid rgba(0,0,0,.08);vertical-align:top}
    .table-scroll{overflow-x:auto}
    .issue-record-content code{font-family:ui-monospace,monospace;font-size:.86em}"""


def author_page() -> str:
    page = ""
    audit = prose_html("audit/dual-audit.md", page)
    synthesis = prose_html("audit/stage-c-synthesis.md", page)
    method = prose_html("audit/execution-method.md", page)
    credits = prose_html("metadata/CREDITS.md", page)
    rulings = prose_html("RULINGS.md", page)
    leg_a = prose_html("audit/stage-c/author-leg-a-gpt-6.2-sol.md", page)
    author_words = words(read_src("essays/author-essay-FROZEN.md"))
    machine_words = words(read_src("essays/machine-essay-FROZEN.md"))
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Audit for Signal &amp; Noise Issue 42, {html.escape(AUTHOR_TITLE)}: ethical-floor check, GPT-6.2 Sol Stage C objections, cross-picks, and full machine-essay audit.">
  <title>Issue 42 Audit - {html.escape(AUTHOR_TITLE)}</title>
  <link rel="stylesheet" href="../../assets/styles.css?v={CSS_V}">
  <link rel="stylesheet" href="../../assets/sn-header.css">
  <script src="../../assets/site.js?v={JS_V}" defer></script>
  <style>
{AUDIT_RECORD_INLINE_CSS}
  </style>
</head>
<body class="issue-record">
  {site_header("../../")}
  <main id="main">
    <section class="page-hero">
      <div class="shell page-hero-grid">
        <div>
          <div class="issue-eyebrow"><p class="eyebrow">Issue 42 &middot; December 19, 2026 &middot; Synthia Cipher</p></div>
          <h1 class="page-title">{html.escape(AUTHOR_TITLE)}</h1>
          <p class="lede">Audit for Issue 42 (December 19, 2026). Companions: the <a href="{AUTHOR_WEB}">human/AI essay</a>, the <a href="{MACHINE_WEB}">machine essay</a>, and the <a href="{SOURCE_WEB}">author&rsquo;s raw notes</a> written without AI.</p>
          {nav_top("author-audit")}
        </div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="shell reading-layout">
        <article class="reading-content issue-record-content">
          <section class="content-section" id="start">
            <p class="eyebrow">Audit record</p>
            <h2>The essay is the judgment. This page is the inspection surface.</h2>
            {audio_note_html()}
            <div class="callout mint"><p><strong>Canonicality.</strong> Signal &amp; Noise stands behind Issue 42, <em>{html.escape(AUTHOR_TITLE)}</em>. The machine essay, <a href="{MACHINE_WEB}">{html.escape(MACHINE_TITLE)}</a>, is an independent companion (<a href="machine-version/">inspection copy</a>). Author freeze sha256 <code>{AUTHOR_HASH}</code> ({author_words} whitespace tokens in Markdown). Machine freeze sha256 <code>{MACHINE_HASH}</code> ({machine_words} whitespace tokens).</p></div>
            {RULING_BLOCK}
            {CROSS_PICKS_BLOCK}
          </section>
          <section class="content-section" id="audit">
            <h2>Dual audit</h2>
            {audit}
          </section>
          <section class="content-section" id="rulings">
            <h2>Rulings</h2>
            {rulings}
          </section>
          <section class="content-section" id="method">
            <h2>How the audit was run</h2>
            {method}
          </section>
          <section class="content-section" id="stage-c">
            <h2>Stage C synthesis</h2>
            {synthesis}
            <h2 id="stage-c-author-sol">Official Stage C raw return — author essay, GPT-6.2 Sol (low)</h2>
            {leg_a}
          </section>
          <section class="content-section" id="credits">
            <h2>Credits and cost</h2>
            <p>Actual OpenRouter API-reported total <strong>${COST_TOTAL}</strong> across 12 paid calls (Stage C audits: ${AUDIT_COST}).</p>
            {credits}
            <p>Per-run ledger: <a href="source/metadata/costs.json">costs.json</a>. Isolation check: <a href="source/metadata/isolation.json">isolation.json</a>.</p>
          </section>
          <section class="content-section" id="source-material">
            <h2>Author&rsquo;s raw notes</h2>
            <p>The author&rsquo;s raw notes were written without AI; a separately marked AI-verified link reference block was appended only for offline drafting models. Newsletter page: <a href="{SOURCE_WEB}">Author&rsquo;s raw notes — Issue 42</a>. Raw file: <a href="source/essays/source-material-PUBLIC.md">source-material-PUBLIC.md</a>.</p>
          </section>
          {nav_bottom("author-audit")}
        </article>
      </div>
    </section>
  </main>
  {site_footer("../../")}
</body>
</html>
"""


PROVENANCE_CSS = """    .issue-record-content .provenance{margin:0 0 1.5rem;padding:1.15rem 1.35rem;border:1px solid rgba(111,181,190,.35);border-left:4px solid var(--sky-strong);border-radius:0 var(--radius-sm) var(--radius-sm) 0;background:var(--paper-blue);color:var(--ink);font-size:.94rem;line-height:1.55}
    .issue-record-content .provenance p{margin:.45rem 0;max-width:var(--measure)}
    .issue-record-content .provenance-label{font-size:.74rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:var(--navy-2);margin:0 0 .35rem}
    .issue-record-content .provenance-question{font-family:var(--font-serif);font-size:1.14rem;line-height:1.48;color:var(--ink)}
    .issue-record-content .callout p+p,.issue-record-content .callout ul{margin-top:.65rem}"""

DEVELOPMENT_INLINE_CSS = """    .issue-record .page-title{font-size:clamp(2.2rem,4.5vw,3.4rem);max-width:26ch;line-height:1.06}
    .issue-record-content h3,.issue-record-content h4{margin-top:1.6rem}
    .issue-record-content hr{border:0;border-top:1px solid var(--line);margin:1.6rem 0}
    .issue-record-content table{width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0}
    .issue-record-content th,.issue-record-content td{text-align:left;padding:.45rem .55rem;border-bottom:1px solid var(--line);vertical-align:top}
    .table-scroll{overflow-x:auto}
    .issue-record-content code{font-family:ui-monospace,monospace;font-size:.86em}
    .issue-record-content .frame{border:1px solid var(--line);border-radius:var(--radius-md);padding:1.1rem 1.25rem;margin:1.25rem 0 1.6rem;background:var(--paper-bright)}
    .issue-record-content .frame p{margin:.55rem 0;max-width:var(--measure)}
    .issue-record-content .frame .frame-name{display:block;font-size:.74rem;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);margin-bottom:.45rem}
    .issue-record-content .meta{color:var(--muted);font-size:.88rem;margin:.25rem 0 1.25rem}
    .issue-record-content pre.seed{white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:.84rem;line-height:1.5;background:rgba(16,40,58,.035);padding:.85rem 1rem;border-radius:var(--radius-sm);overflow-x:auto;margin:.5rem 0 1rem}
    .visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
    .issue-record-content .chat-legend{background:var(--paper-bright);border-color:var(--line);color:var(--ink-soft);border-radius:var(--radius-md);margin:1rem 0 1.6rem}
    .issue-record-content .thread{margin:1.35rem 0}
    .issue-record-content .thread .turn p{max-width:none}
    .issue-record-content .thread .step{background:var(--paper-bright);border-color:var(--line-strong);color:var(--ink-soft)}
    .issue-record-content .thread .step b{color:var(--ink)}
    .issue-record-content .thread .day{color:var(--muted)}
    .issue-record-content .thread details.artifact{margin:.55rem 0 0;border-radius:var(--radius-sm);background:var(--paper-bright);color:var(--ink);border:1px solid var(--line);box-shadow:none}
    .issue-record-content .thread details.artifact+details.artifact{margin-top:.5rem}
    .issue-record-content .thread .turn.human details.artifact{border-color:rgba(255,255,255,.35)}
    .issue-record-content .thread details.artifact>summary{font-family:var(--font-sans);font-size:.86rem;font-weight:650;line-height:1.35;padding:.5rem .75rem;color:var(--ink)}
    .issue-record-content .thread details.artifact>summary::after{width:22px;height:22px;font-size:.88rem}
    .issue-record-content .thread details.artifact[open]>summary{border-bottom:1px solid var(--line)}
    .issue-record-content .thread details.artifact .artifact-body{padding:.7rem .95rem .85rem;font-size:.92rem;line-height:1.6;color:var(--ink)}
    .issue-record-content .thread details.artifact .artifact-body a{color:var(--navy-2)}
    .issue-record-content .thread details.artifact .artifact-body h1{font-family:var(--font-serif);font-size:1.45rem;line-height:1.18;margin:.4rem 0 .7rem}
    .issue-record-content .thread details.artifact .artifact-body h2{font-family:var(--font-serif);font-size:1.2rem;line-height:1.22;margin:1.2rem 0 .5rem}
    .issue-record-content .thread details.artifact .artifact-body h3{font-family:var(--font-serif);font-size:1.05rem;line-height:1.25;margin:1rem 0 .4rem}
    .issue-record-content .thread details.artifact .artifact-body h4{font-size:.96rem;margin:.9rem 0 .35rem}"""


def machine_essay_page() -> str:
    body = essay_body_html("essays/machine-essay-FROZEN.md", "machine-version", True, True)
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{html.escape(MACHINE_TITLE)}: the machine essay for Signal &amp; Noise Issue 42, inspection copy of machine-essay-FROZEN.md.">
  <title>The Machine's Version - {html.escape(MACHINE_TITLE)}</title>
  <link rel="stylesheet" href="../../../assets/styles.css?v={CSS_V}">
  <link rel="stylesheet" href="../../../assets/sn-header.css">
  <script src="../../../assets/site.js?v={JS_V}" defer></script>
  <style>
{AUDIT_RECORD_INLINE_CSS}
{PROVENANCE_CSS}
  </style>
</head>
<body class="issue-record">
  {site_header("../../../")}
  <main id="main">
    <section class="page-hero">
      <div class="shell page-hero-grid">
        <div>
          <div class="issue-eyebrow"><p class="eyebrow">Issue 42 &middot; December 19, 2026 &middot; The machine&rsquo;s version</p></div>
          <h1 class="page-title">{html.escape(MACHINE_TITLE)}</h1>
          <p class="lede"><em>{html.escape(MACHINE_DEK)}</em></p>
          {nav_top("machine-essay")}
        </div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="shell reading-layout">
        <article class="reading-content issue-record-content">
          <section class="content-section" id="essay">
            {provenance_aside("../")}
            <div class="callout"><p><strong>About this piece.</strong> This is the machine-only essay for Issue 42, anchored on Claude Fable 5.2 (~87% verbatim) with targeted mechanisms from GPT-6.3 Astra and Gemini 4 Neon, produced by an isolated AI editor subagent with zero access to the author&rsquo;s raw notes or question brainstorm. Findings live on <a href="audit/">its audit</a>. Newsletter page: <a href="{MACHINE_WEB}">{html.escape(MACHINE_TITLE)}</a>. Freeze sha256 <code>{MACHINE_HASH}</code>.</p></div>
            {body}
            <div class="callout mint"><p><strong>Cross-Pick.</strong> After the isolated AI editor locked <em>The End of the Favor</em> (Claude Fable 5.2 base + Astra &amp; Neon mechanisms), the human author read all four raw machine runs and named the contrarian <strong>Muse Wonder</strong> draft (<em>The Age of Starting Over</em>, <a href="../development/#machine-muse">read it here</a>) as their pick.</p></div>
          </section>
          {nav_bottom("machine-essay")}
        </article>
      </div>
    </section>
  </main>
  {site_footer("../../../")}
</body>
</html>
"""


def machine_audit_page() -> str:
    page = "machine-version/audit"
    audit = prose_html("audit/dual-audit.md", page)
    synthesis = prose_html("audit/stage-c-synthesis.md", page)
    method = prose_html("audit/execution-method.md", page)
    credits = prose_html("metadata/CREDITS.md", page)
    rulings = prose_html("RULINGS.md", page)
    leg_a = prose_html("audit/stage-c/machine-leg-a-gpt-6.2-sol.md", page)
    machine_words = words(read_src("essays/machine-essay-FROZEN.md"))
    cross = CROSS_PICKS_BLOCK.replace('href="development/', 'href="../../development/')
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Machine audit for Signal &amp; Noise Issue 42, {html.escape(MACHINE_TITLE)}: ethical-floor check, GPT-6.2 Sol Stage C objections, cross-picks, and audit trail.">
  <title>Audit of the Machine's Version - {html.escape(MACHINE_TITLE)}</title>
  <link rel="stylesheet" href="../../../../assets/styles.css?v={CSS_V}">
  <link rel="stylesheet" href="../../../../assets/sn-header.css">
  <script src="../../../../assets/site.js?v={JS_V}" defer></script>
  <style>
{AUDIT_RECORD_INLINE_CSS}
  </style>
</head>
<body class="issue-record">
  {site_header("../../../../")}
  <main id="main">
    <section class="page-hero">
      <div class="shell page-hero-grid">
        <div>
          <div class="issue-eyebrow"><p class="eyebrow">Issue 42 &middot; December 19, 2026 &middot; Machine&rsquo;s version</p></div>
          <h1 class="page-title">{html.escape(MACHINE_TITLE)}</h1>
          <p class="lede">Machine audit for Issue 42 (December 19, 2026). Companions: the <a href="{MACHINE_WEB}">machine essay</a> (<a href="../">inspection copy</a>), the <a href="{AUTHOR_WEB}">human/AI essay</a> (<a href="../../">its audit</a>), and the <a href="{SOURCE_WEB}">author&rsquo;s raw notes</a> written without AI.</p>
          {nav_top("machine-audit")}
        </div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="shell reading-layout">
        <article class="reading-content issue-record-content">
          <section class="content-section" id="start">
            <p class="eyebrow">Machine audit record</p>
            <h2>The essay is the machine&rsquo;s. This page is its inspection surface.</h2>
            {audio_note_html()}
            <div class="callout mint"><p><strong>Canonicality.</strong> This page audits the machine essay for Issue 42, <em>{html.escape(MACHINE_TITLE)}</em> (<code>machine-essay-FROZEN.md</code>, sha256 <code>{MACHINE_HASH}</code>, {machine_words} whitespace tokens; synthesis anchored on Claude Fable 5.2 with mechanisms from GPT-6.3 Astra and Gemini 4 Neon). Inspection copy: <a href="../">here</a>. Author audit: <a href="../../">here</a>. Development record: <a href="../../development/">the conversation behind this</a>.</p></div>
            {RULING_BLOCK}
            {cross}
          </section>
          <section class="content-section" id="audit">
            <h2>Dual audit</h2>
            {audit}
          </section>
          <section class="content-section" id="rulings">
            <h2>Rulings</h2>
            {rulings}
          </section>
          <section class="content-section" id="method">
            <h2>How the audit was run</h2>
            {method}
          </section>
          <section class="content-section" id="stage-c">
            <h2>Stage C synthesis</h2>
            {synthesis}
            <h2 id="stage-c-machine-sol">Official Stage C raw return — machine essay, GPT-6.2 Sol (low)</h2>
            {leg_a}
          </section>
          <section class="content-section" id="credits">
            <h2>Credits and cost</h2>
            <p>Actual OpenRouter API-reported total <strong>${COST_TOTAL}</strong> across 12 paid calls (Stage C audits: ${AUDIT_COST}).</p>
            {credits}
            <p>Per-run ledger: <a href="../../source/metadata/costs.json">costs.json</a>. Isolation check: <a href="../../source/metadata/isolation.json">isolation.json</a>.</p>
          </section>
          {nav_bottom("machine-audit")}
        </article>
      </div>
    </section>
  </main>
  {site_footer("../../../../")}
</body>
</html>
"""


def source_index(page_dir: str) -> str:
    rows = []
    for path in sorted(p for p in SOURCE.rglob("*") if p.is_file()):
        rel = path.relative_to(SOURCE).as_posix()
        href = public_href(rel, page_dir)
        rows.append(
            f'<li><a href="{html.escape(href, quote=True)}"><code>{html.escape(rel)}</code></a> '
            f"({path.stat().st_size} bytes, sha256 {sha256(path)[:16]}\u2026)</li>"
        )
    return "<ul>" + "\n".join(rows) + "</ul>"


DECISION_QUOTES = {
    "request_q": QUESTIONS[0],
    "model_note": "Also on a technical note, let\u2019s start using Fable 5.2 (high) and GPT Astra 6.3 (high) instead of \u201cmax\u201d thinking for these essays - since max thinking is considerably more expensive, I\u2019m not sure the extra thinking is adding much for these essays, and even at (high) thinking, Astra and Fable still have at or near the highest Artificial Analysis Intelligence Index of all  the models we are using here.",
    "splice_dir": "OK, all of these are good and I agree that either Muse should be the base, updated to incorporate the fact that GTA 6 was released earlier this year. and perhaps using Gemini's better ending *or*, I'm almost tempted to see if we could cut some paragraphs from the Gemini essay and transplant in the best parts from Muse: \"The deepest level of the game, though, is perspective.",
    "rev2_edit": "OK, this is excellent, but let's cut this paragraph: \"I may not hold an official geezer card yet, though far more of middle age lies behind me than ahead. Until I began tinkering with AI earlier this year, I never imagined software could offer that mix of absorption and purpose. Yet I have found myself hooked on building [projects](https://www.signalandnoise.email/projects/) that once would have required a small studio: automated morning briefings, interactive visual essays exploring philosophy and biomechanics, even side quests formalizing mathematical proofs. The thrill isn't watching a machine press a button for you. It is steering an unruly collaborator, refining an idea through dozens of false starts, and discovering that decades of disparate reading and eclectic obsessions suddenly cash out as creative leverage.\"...not out of a false sense of modesty, but because the essay loses steam here imo...  And let's tweak \"He would repeat it, calmly, sincerely, until the storm lost energy.\" to \"He would repeat some version of this, calmly, sincerely, until the storm lost energy.\"  And let's tweak \"one where patience and a lifetime of lived experience finally run the table\" to something close to \"one where patience and a lifetime of lived experience finally turn the tables\"...if this works without breaking anything...",
    "lock_it": "Let's Lock it!",
    "machine_crosspick": "My favoriate cross-pick is the contrarian Muse Wonder (probably because it is closest in tone/optimism to mine) and just FYI, of the three remaining that converged, I like Neon followed closely by Fable and then GPT's essay.",
}

AUTHOR_LABEL = "The author"
EDITOR = "Gemini · editorial partner"


def _quote_ok() -> None:
    record = read_src("development/DECISION-RECORD.md")
    for key, quote in DECISION_QUOTES.items():
        if quote not in record:
            raise SystemExit(f"{key} quote is not verbatim in DECISION-RECORD.md")
    machine_verbatim = read_src("development/machine-question-VERBATIM.md")
    machine_prompt = read_src("development/machine-question.md")
    for q in QUESTIONS:
        if q not in machine_verbatim or q not in machine_prompt:
            raise SystemExit("machine question not verbatim in machine-question files")


def _esc_quote(text: str) -> str:
    return "<p>" + html.escape(text, quote=False) + "</p>"


def _artifact(summary: str, body: str, anchor: str | None = None, is_open: bool = False) -> str:
    aid = f' id="{anchor}"' if anchor else ""
    op = " open" if is_open else ""
    return f'<details class="artifact"{aid}{op}><summary>{summary}</summary><div class="artifact-body">{body}</div></details>'


def _human(when: str, body: str, anchor: str | None = None) -> str:
    aid = f' id="{anchor}"' if anchor else ""
    label = f"{AUTHOR_LABEL} · {when}"
    return f'<div class="turn human"{aid} role="group" aria-label="{html.escape(label, quote=True)}"><div class="who">{html.escape(label)}</div><div class="bubble-text">{body}</div></div>'


def _ai(who: str, body: str, anchor: str | None = None) -> str:
    aid = f' id="{anchor}"' if anchor else ""
    return f'<div class="turn ai"{aid} role="group" aria-label="{html.escape(who, quote=True)}"><div class="who">{html.escape(who)}</div><div class="bubble-text">{body}</div></div>'


def _step(body: str, block: bool = False, anchor: str | None = None) -> str:
    aid = f' id="{anchor}"' if anchor else ""
    cls = "step block" if block else "step"
    return f'<div class="{cls}"{aid} role="note"><span class="visually-hidden">Process step: </span>{body}</div>'


def conversation_thread(page: str) -> str:
    _quote_ok()
    P = lambda rel: prose_html(rel, page)  # noqa: E731
    src = lambda rel: html.escape(public_href(rel, page), quote=True)  # noqa: E731
    parts: list[str] = []
    parts.append('<div class="day">Saturday, December 19, 2026 · times PT</div>')
    parts.append(_step(
        "Before starting Issue 42 drafting, the author briefly brainstormed with Gemini (web app) to shape an open, non-leaking originating question for the Machine Essay that fenced off standard eldercare/medical/scam priors without leaking any metaphors from the author&rsquo;s raw notes. The author selected Option 3 (the most open prompt)."
        + _artifact("Pre-drafting question brainstorm (author + Gemini web app)", P("development/question-brainstorm.md"), "question-brainstorm"),
        block=True,
    ))
    parts.append(_human(
        "issue request & model budget · Dec 19, 12:53 PM",
        "<blockquote>" + _esc_quote(DECISION_QUOTES["request_q"]) + "</blockquote>"
        + _esc_quote(DECISION_QUOTES["model_note"])
        + _artifact("Author's raw notes (written without AI) + separate AI link reference",
                    '<div id="source-material"></div>' + source_material_html())
        + _artifact("Editorial prompt (verbatim)", P("development/editorial-prompt.md"), "editorial-prompt")
        + _artifact("Machine-only question (verbatim)", P("development/machine-question-VERBATIM.md")),
        anchor="request",
    ))
    parts.append(_step(
        f'Verified the three URLs cited in the raw notes (HN <code>item?id=50927560</code> via live HN API, <code>@DeryaTR_</code>, and <code>/projects/</code>) and launched four isolated author-assist OpenRouter runs from the identical <a href="{src("development/submitted-prompt.md")}">submitted prompt</a> ($0.875224 total, 0 retries, with Claude Fable 5.2 and GPT-6.3 Astra on <code>reasoning: high</code>). '
        "In parallel, a completely isolated Machine Essay subagent (zero exposure to the author&rsquo;s raw notes, question brainstorm, or drafts) designed the machine essay prompt and ran all four models ($1.881101 across 6 calls including two length-exhausted Gemini 4 Neon <code>xhigh</code> attempts before a clean <code>high</code> fallback).",
        block=True, anchor="submitted-prompt",
    ))
    author_drafts = [
        ("author-fable", "Claude Fable 5.2 · reasoning high", "“GTA 6 for Geezers” · 934 body words · 0 em dashes · $0.396016", "development/author-alternatives/01-claude-fable-5.2.md"),
        ("author-astra", "GPT-6.3 Astra · reasoning high", "“GTA 6 for Geezers” · 1,111 body words · 0 em dashes · $0.195504", "development/author-alternatives/02-gpt-6.3-astra.md"),
        ("author-neon", "Gemini 4 Neon · reasoning xhigh", "“Why AI Is \"GTA 6\" for Geezers” · 1,059 body words · 14 em dashes · $0.176484 · selected as base by author", "development/author-alternatives/03-gemini-4-neon.md"),
        ("author-muse", "Muse Wonder · reasoning max", "“AI Is GTA 6 for Geezers” · 1,239 body words · 9 em dashes · $0.107220 · AI editorial partner's cross-pick & 7-paragraph splice contributor", "development/author-alternatives/04-muse-wonder.md"),
    ]
    for anchor, who, meta, rel in author_drafts:
        parts.append(_ai(who + " · author-assist draft",
                         f'<p class="meta-line">{html.escape(meta)}</p>' + _artifact("Full output as returned", P(rel), anchor)))
    parts.append(_ai(EDITOR + " · initial recommendation",
                     "<p>Recorded Muse Wonder as #1 single-draft cross-pick before the author chose, noting it was the only run to unify both halves of the raw notes without overclaiming AI objectivity.</p>"
                     + _artifact("Author comparison notes", P("development/author-comparison.md"), "author-comparison")))
    parts.append(_step(
        "Isolated Machine Essay subagent ran four isolated models on the originating question alone and sealed its verdict until the author essay locked "
        f'(<a href="{src("metadata/isolation.json")}">isolation record</a>).'
        + _artifact("Full machine prompt as sent", P("development/machine-question.md"), "machine-question"),
        block=True, anchor="alternatives",
    ))
    machine_drafts = [
        ("machine-fable", "Claude Fable 5.2 · reasoning high", "“The End of the Favor” · 1,071 body words · 0 em dashes · $0.303320 · primary base (~87% verbatim)", "development/machine-alternatives/01-claude-fable-5.2.md"),
        ("machine-astra", "GPT-6.3 Astra · reasoning high", "“The Privilege of Being Asked” · 1,059 body words · 0 em dashes · $0.129904 · synthesis contributor (present tense + reverse-education loop)", "development/machine-alternatives/02-gpt-6.3-astra.md"),
        ("machine-neon", "Gemini 4 Neon · reasoning high (fallback)", "“The End of Being Asked” · 1,101 body words · 0 em dashes · $0.327771 (+$0.962262 across 2 xhigh attempts) · synthesis contributor (late-career doorway + Tuesday favors)", "development/machine-alternatives/03-gemini-4-neon.md"),
        ("machine-muse", "Muse Wonder · reasoning max", "“The Age of Starting Over” · 1,046 body words · 0 em dashes · $0.157844 · contrarian runner-up & human author's cross-pick", "development/machine-alternatives/04-muse-wonder.md"),
    ]
    for anchor, who, meta, rel in machine_drafts:
        parts.append(_ai(who + " · machine-only essay",
                         f'<p class="meta-line">{html.escape(meta)}</p>' + _artifact("Full essay as returned", P(rel), anchor)))
    parts.append(_ai("Isolated Machine Essay Editor (Gemini subagent) · synthesis & selection",
                     "<p>Noted 3-of-4 independent convergence on disappearing intergenerational favors; anchored on Claude Fable 5.2 (<em>The End of the Favor</em>, ~87% verbatim) and integrated targeted causal mechanisms from GPT-6.3 Astra and Gemini 4 Neon (1,145 body words, 0 em dashes).</p>"
                     + _artifact("Isolated machine comparison", P("development/machine-comparison.md"), "machine-comparison")))
    parts.append(_human("base selection & Muse transplant · Dec 19, 1:59 PM", _esc_quote(DECISION_QUOTES["splice_dir"]), anchor="selection"))
    parts.append(_ai(EDITOR + " · Rev 1 splice",
                     "<p>Verified <em>Grand Theft Auto VI</em> launched worldwide November 19, 2026; built Rev 1 on Gemini 4 Neon&rsquo;s opening and ending with Muse Wonder&rsquo;s 7-paragraph grandfather, perspective-widening, and golden-retriever/mirror &ldquo;To be sure&rdquo; center transplanted in; removed all em dashes (0 em dashes) and pre-audit overclaims. Body: 1,248 words.</p>"
                     + _artifact("Revision 1", P("development/revision-history/rev-01.md"), "revisions")))
    parts.append(_human("cut self-projects detour & tighten lines · Dec 19, 2:13 PM", _esc_quote(DECISION_QUOTES["rev2_edit"])))
    parts.append(_ai(EDITOR + " · Rev 2",
                     "<p>Cut the self-projects paragraph (preserving links to <code>/projects/</code> and <code>/daily-state/</code> inside the weights-only paragraph), avoided repeating &ldquo;some version of,&rdquo; and updated &ldquo;run the table&rdquo; to &ldquo;turn the tables.&rdquo; Body: 1,133 words, 0 em dashes.</p>"
                     + _artifact("Revision 2", P("development/revision-history/rev-02.md"))))
    parts.append(_human("lock · Dec 19, 2:16 PM", _esc_quote(DECISION_QUOTES["lock_it"]), anchor="approval"))
    parts.append(_step(
        f"Froze both essays read-only (author sha256 <code>{AUTHOR_HASH}</code>; machine sha256 <code>{MACHINE_HASH}</code>) "
        f"and ran independent GPT-6.2 Sol (low) Stage C audits (${AUDIT_COST}). "
        "Both freezes cleared the Ethical Floor (FLOOR count: 0) on the first pass."
        + _artifact("Final frozen author essay", P("essays/author-essay-FROZEN.md"), "freeze"),
        block=True,
    ))
    parts.append(_ai("GPT-6.2 Sol · reasoning low · official critic of the author essay",
                     _artifact("Objections as returned", P("audit/stage-c/author-leg-a-gpt-6.2-sol.md"))))
    parts.append(_ai("GPT-6.2 Sol · reasoning low · official critic of the machine essay",
                     _artifact("Objections as returned", P("audit/stage-c/machine-leg-a-gpt-6.2-sol.md"))))
    parts.append(_human("machine cross-pick · Dec 19, 2:57 PM", _esc_quote(DECISION_QUOTES["machine_crosspick"]), anchor="cross-pick-turn"))
    return '<div class="thread" aria-label="Conversation, start to finish">' + "\n".join(parts) + "</div>"


def development_page() -> str:
    page = "development"
    decision = prose_html("development/DECISION-RECORD.md", page)
    credits = prose_html("metadata/CREDITS.md", page)
    isolation = html.escape(read_src("metadata/isolation.json"))
    costs = html.escape(read_src("metadata/costs.json"))
    index = source_index(page)
    thread = conversation_thread(page)
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Extended Development Record for Signal &amp; Noise Issue 42, {html.escape(AUTHOR_TITLE)}: pre-drafting question brainstorm, verbatim author turns, all eight isolated model drafts, cross-model splices, cross-picks, and Stage C audit.">
  <title>Extended Development Record - {html.escape(AUTHOR_TITLE)}</title>
  <link rel="stylesheet" href="../../../assets/styles.css?v={CSS_V}">
  <link rel="stylesheet" href="../../../assets/sn-header.css">
  <link rel="stylesheet" href="../../edr-chat.css?v={EDR_CSS_V}">
  <script src="../../edr-chat.js" defer></script>
  <script src="../../../assets/site.js?v={JS_V}" defer></script>
  <style>
{DEVELOPMENT_INLINE_CSS}
    {SRC_CSS}
  </style>
</head>
<body class="issue-record">
  {site_header("../../../")}
  <main id="main">
    <section class="page-hero">
      <div class="shell page-hero-grid">
        <div>
          <div class="issue-eyebrow"><p class="eyebrow">Issue 42 &middot; December 19, 2026 &middot; Extended Development Record</p></div>
          <h1 class="page-title">Extended Development Record &mdash; {html.escape(AUTHOR_TITLE)}</h1>
          <p class="lede">Issue 42, December 19, 2026. The conversation behind both essays, start to finish: pre-drafting question brainstorm, verbatim author turns, all eight isolated model drafts, cross-model splices, cross-picks, and the independent GPT-6.2 Sol (low) audit.</p>
          {nav_top("development")}
        </div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="shell reading-layout">
        <article class="reading-content issue-record-content">
          <section class="content-section" id="overview">
            <div class="frame"><span class="frame-name">Read first &mdash; what this record is</span>
              <p>Issue 42 pairs a Gemini 4 Neon base essay with an author-directed 7-paragraph transplant from Muse Wonder against an independent machine essay (<em>The End of the Favor</em>) anchored on Claude Fable 5.2 (~87% verbatim) with mechanisms from GPT-6.3 Astra and Gemini 4 Neon, produced by an isolated Gemini subagent that never saw the author&rsquo;s raw notes or question brainstorm. Official Stage C critic: GPT-6.2 Sol (<code>low</code>).</p>
              {audio_note_html()}
              <p>{html.escape(STATUS)}</p>
            </div>
            <div class="chat-legend" aria-label="Legend">
              <span><i class="k-human" aria-hidden="true"></i> Right, blue: <b>the author</b> (quoted verbatim)</span>
              <span><i class="k-ai" aria-hidden="true"></i> Left, grey: <b>AI</b> (by model or editorial partner)</span>
              <span><i class="k-note" aria-hidden="true"></i> Centre: process steps (runs, freezes, hashes, audits)</span>
            </div>
          </section>
          <section class="content-section" id="conversation">
            <h2>The conversation, start to finish</h2>
            <p class="meta">Long artifacts are collapsed; open any of them to read the full text.</p>
            {thread}
          </section>
          <section class="content-section" id="decision-record">
            <h2>Reference</h2>
            <div class="frame" id="decision"><span class="frame-name">Decision record: decisions, runs, revisions, costs</span>
              {decision}
            </div>
            <div class="frame" id="credits"><span class="frame-name">Credits, cost, isolation</span>
              <p>Actual OpenRouter API-reported total <strong>${COST_TOTAL}</strong>.</p>
              {credits}
              <h3>costs.json</h3>
              <pre class="seed">{costs}</pre>
              <h3>isolation.json</h3>
              <pre class="seed">{isolation}</pre>
            </div>
          </section>
          <section class="content-section" id="files">
            <h2>Source files</h2>
            <p class="meta">Every public file for Issue 42.</p>
            {index}
          </section>
          {nav_bottom("development")}
        </article>
      </div>
    </section>
  </main>
  {site_footer("../../../")}
</body>
</html>
"""


INDEX_ROW = """          <article class="issue-row" data-issue-row data-status="complete" data-search="42 issue 42 why ai is gta 6 for geezers the end of the favor aging second half of life wisdom table derya unutmaz stillwater grandfather context window grand theft omniscience cross-picks raw notes source material machine companion machine-version issue-042-source-material">
            <div class="issue-index">42</div>
            <div class="issue-copy"><a href="https://scipher888.github.io/signal-noise-audit-snapshot/issues/issue-042/">Why AI Is &ldquo;GTA 6&rdquo; for Geezers</a></div>
          </article>
"""


def sync_issue_count(text: str) -> str:
    rows = text.count("data-issue-row")
    return re.sub(r">\d+ issues shown<", f">{rows} issues shown<", text)


def index_lists_issue(index: str, number: int) -> bool:
    shown = re.search(r">(\d+) issues shown<", index)
    rows = index.count("data-issue-row")
    return (
        index.count(f'issues/issue-{number:03d}/"') == 1
        and shown is not None
        and int(shown.group(1)) == rows
        and rows >= number
    )


def patch_index() -> None:
    text = ISSUES_INDEX.read_text(encoding="utf-8")
    if "issues/issue-042/" not in text:
        needle = '          <article class="issue-row" data-issue-row data-status="complete" data-search="41 issue 41'
        if needle not in text:
            raise SystemExit("issues index anchor for issue 41 not found")
        text = text.replace(needle, INDEX_ROW + needle, 1)
    else:
        text = re.sub(
            r'          <article class="issue-row" data-issue-row data-status="complete" data-search="42 issue 42.*?</article>\n',
            lambda _m: INDEX_ROW,
            text,
            count=1,
            flags=re.S,
        )
    ISSUES_INDEX.write_text(sync_issue_count(text), encoding="utf-8")


PAGES = ["index.html", "machine-version/index.html", "machine-version/audit/index.html", "development/index.html"]


def write_pages() -> None:
    verify_sources()
    pages = {
        ROOT / "index.html": author_page(),
        ROOT / "machine-version" / "index.html": machine_essay_page(),
        ROOT / "machine-version" / "audit" / "index.html": machine_audit_page(),
        ROOT / "development" / "index.html": development_page(),
    }
    for path, content in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    patch_index()


def _strip_md_for_match(para: str) -> str:
    para = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", para)
    para = re.sub(r"\*\*([^*]+)\*\*", r"\1", para)
    para = re.sub(r"\*([^*]+)\*", r"\1", para)
    return para.strip()


def check_pages() -> None:
    verify_sources()
    blobs = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
    author, machine, maudit, dev = (blobs[p] for p in PAGES)
    index = ISSUES_INDEX.read_text(encoding="utf-8")
    # Privacy, secret, email, and local-path linter across all rendered pages AND source files
    scan_targets = list(blobs.items()) + [
        (f"source/{p.relative_to(SOURCE).as_posix()}", p.read_text(encoding="utf-8"))
        for p in sorted(SOURCE.rglob("*"))
        if p.is_file()
    ]
    for name, blob in scan_targets:
        if re.search(r"\bJoel\b|\bTess\b", blob):
            raise SystemExit(f"private name in {name}")
        if any(bad in blob for bad in ("sk-or-", "xai-", "OPENROUTER_API", "XAI_API_KEY", "/Users/", "/workspace/", "/home/box", "dropbox.com", "rlkey=")):
            raise SystemExit(f"secret-like or local path in {name}")
        if re.search(r"[A-Za-z0-9._%+-]+@(?:gmail|hotmail|yahoo|aol)\.[A-Za-z]{2,}", blob):
            raise SystemExit(f"private email leaked in {name}")
        if re.search(r"\bt3\d\d[us]\d*\b|gen-\d{6,}", blob):
            raise SystemExit(f"internal message or generation id in {name}")
    # Machine question verbatim before body
    for q in QUESTIONS:
        if f'<p class="provenance-question">{html.escape(q)}</p>' not in machine:
            raise SystemExit("machine question not verbatim on inspection page")
    if machine.index("</aside>") > machine.index("A woman of seventy-eight receives a letter"):
        raise SystemExit("provenance aside must precede the essay")
    # Every paragraph of machine essay present
    essay = read_src("essays/machine-essay-FROZEN.md")
    machine_plain = html.unescape(re.sub(r"<[^>]+>", "", machine))
    for para in [p.strip() for p in essay.split("\n\n")]:
        if para.startswith("#") or para.startswith(">"):
            continue
        plain_para = _strip_md_for_match(para)
        if plain_para not in machine_plain:
            raise SystemExit(f"machine essay paragraph missing from inspection page: {plain_para[:60]}")
    # Author freeze paragraphs present in development record
    author_essay = read_src("essays/author-essay-FROZEN.md")
    dev_plain = html.unescape(re.sub(r"<[^>]+>", "", dev))
    for para in [p.strip() for p in author_essay.split("\n\n") if p.strip() and not p.startswith("#") and not p.startswith(">")]:
        plain = _strip_md_for_match(para)
        if plain not in dev_plain:
            raise SystemExit(f"author freeze paragraph missing from development record: {plain[:60]}")
    # Source material verbatim
    mix = re.search(r'<div class="src-mix">(.*?)</div>', dev, re.S).group(1)
    if html.unescape(re.sub(r"<[^>]+>", "", mix)) != read_src("essays/source-material-PUBLIC.md"):
        raise SystemExit("source material on development page is not verbatim")
    # Anchors & cross-picks & chrome hygiene
    for anchor in ["question-brainstorm", "author-fable", "author-astra", "author-neon", "author-muse", "machine-fable", "machine-astra", "machine-neon", "machine-muse", "machine-question", "revisions", "source-material", "alternatives", "decision", "freeze"]:
        if f'id="{anchor}"' not in dev:
            raise SystemExit(f"missing development section {anchor}")
    if "Cross-Picks" not in author or "Cross-Picks" not in maudit:
        raise SystemExit("cross-picks missing from audit pages")
    if "labeled by model" in dev.lower():
        raise SystemExit("forbidden 'labeled by model' chrome wording in development page")
    for pname, pblob in blobs.items():
        if f'assets/styles.css?v={CSS_V}' not in pblob or '<body class="issue-record">' not in pblob or 'sn-site-foot--shell' not in pblob:
            raise SystemExit(f"{pname} does not match the unified .issue-record design system")
    # Every local href resolves on disk
    for pname, pblob in blobs.items():
        pdir = (ROOT / pname).parent
        for href in re.findall(r'href="([^"]+)"', pblob):
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = (pdir / href.split("#", 1)[0].split("?", 1)[0]).resolve()
            if not target.exists():
                raise SystemExit(f"broken relative href {href} in {pname} -> {target}")
    if not index_lists_issue(index, 42):
        raise SystemExit("issues/index.html does not cleanly list issue 42 with synced count")
    # Idempotency check
    expected = {
        "index.html": author_page(),
        "machine-version/index.html": machine_essay_page(),
        "machine-version/audit/index.html": machine_audit_page(),
        "development/index.html": development_page(),
    }
    for p, exp in expected.items():
        if blobs[p] != exp:
            raise SystemExit(f"{p} is out of date; re-run build.py")
    print(f"OK: issue-042 check passed (4 pages, {len(scan_targets)} files scanned, 0 leaks, hashes & links verified)")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check_pages()
    else:
        write_pages()
        check_pages()
