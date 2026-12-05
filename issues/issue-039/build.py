#!/usr/bin/env python3
"""Rebuild Issue 39 audit pages from issues/issue-039/source.

Adapted from issues/issue-037/build.py (same Markdown renderer, page shells,
chat-bubble development record and derived index count). Frozen Markdown
hashes are checked and never rewritten. Issue 39 is live: its three newsletter
companions were merged (web PR 125) and its two Spotify audio companions are
linked. The source page is the author's own brain dump, all of it written
without AI, published verbatim with its typo.

    python3 issues/issue-039/build.py
    python3 issues/issue-039/build.py --check
"""

from __future__ import annotations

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

AUTHOR_HASH = "c7e3c152f2fd2e6b86c05b533584b32f1b438ae835d92a94cbcbd047140d086c"
MACHINE_HASH = "841c6de38e4fd69cb505c01f8f6edb930d288860faecd45a00af45589b831345"
SOURCE_MATERIAL_HASH = "8aa0bdf7406794aa90a1a2f509eea63232f7c4cf19dd727e47f6bf16300bce11"
COST_TOTAL = Decimal("5.156202776")
AUDIT_COST = "0.180037"
SUPPLEMENTARY_COST = "0.321056776"

AUTHOR_WEB = "https://www.signalandnoise.email/p/in-praise-of-the-ai-dilettante/"
MACHINE_WEB = "https://www.signalandnoise.email/p/the-tutor-who-never-sighs/"
SOURCE_WEB = "https://www.signalandnoise.email/p/issue-039-source-material/"
AUTHOR_AUDIO = "https://open.spotify.com/episode/37FvQ8Ny2wnOAvlza3PJlT"
MACHINE_AUDIO = "https://open.spotify.com/episode/0sh3lw5aSSXznofm7qMNz7"
CSS_V = "de2cc137"
JS_V = "0c872f22"

AUTHOR_TITLE = "In Praise of the AI Dilettante"
MACHINE_TITLE = "The Tutor Who Never Sighs"
MACHINE_DEK = "AI can make dry, difficult subjects enjoyable to learn and to keep up with, provided you let it make you work."
QUESTIONS = (
    "Can AI actually make learning and keeping up with complicated, boring subjects fun? If so, how?",
)

RULING = (
    "Rulings confirmed November 29, 2026: Ruling A for both essays "
    "(November 29, 2026, 9:54 PM PT). Both ship byte-identical to the frozen files. "
    "Every nit and Stage C critique stays on the audit pages. "
    "There is no editor's or correction note above either essay. "
    "The author then merged the Issue 39 pull requests (this record, PR 58, at 10:22:28 PM PST; "
    "the newsletter pages, PR 125, at 10:22:43 PM PST)."
)
STATUS = RULING
WEB_MERGE = "1e7ce159e413a227df2b8d513f6c803db6ce47bd"



def sha256(path: Path) -> str:
    import hashlib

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
        "essays/machine-essay-FROZEN-v1.0.md": MACHINE_HASH,
        "development/machine-alternatives/01-claude-fable-5.2.md": MACHINE_HASH,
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
    # machine freeze is byte-identical to the Fable alternative
    if read_src("essays/machine-essay-FROZEN-v1.0.md") != read_src("development/machine-alternatives/01-claude-fable-5.2.md"):
        raise SystemExit("machine freeze is not byte-identical to the Fable alternative")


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
        href = raw.rstrip(".,;:")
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
            blocks.append(
                f'<h{level} id="{hid}">{render_inline(title, source_file, page_dir)}</h{level}>'
            )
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
                + "".join(
                    f"<th>{render_inline(cell, source_file, page_dir)}</th>" for cell in head
                )
                + "</tr></thead>"
            ]
            body = []
            for row in body_rows[1:]:
                cells = split_cells(row)
                body.append(
                    "<tr>"
                    + "".join(
                        f"<td>{render_inline(cell, source_file, page_dir)}</td>" for cell in cells
                    )
                    + "</tr>"
                )
            html_rows.append("<tbody>" + "".join(body) + "</tbody>")
            blocks.append('<div class="table-scroll"><table>' + "".join(html_rows) + "</table></div>")
            continue
        if re.match(r"^\s*>\s?", line):
            quoted: list[str] = []
            while i < len(lines) and re.match(r"^\s*>\s?", lines[i]):
                quoted.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            blocks.append(
                "<blockquote><p>"
                + render_inline(" ".join(part.strip() for part in quoted), source_file, page_dir)
                + "</p></blockquote>"
            )
            continue
        if re.match(r"^\s*[-*]\s+", line) and not re.match(r"^\s*\*\S", line):
            items = _collect_list(lines, i, r"^\s*[-*]\s+")
            i = items[0]
            blocks.append(
                "<ul>"
                + "".join(
                    f"<li>{render_inline(item, source_file, page_dir)}</li>" for item in items[1]
                )
                + "</ul>"
            )
            continue
        if re.match(r"^\s*\d+\.\s+", line):
            items = _collect_list(lines, i, r"^\s*\d+\.\s+")
            i = items[0]
            blocks.append(
                "<ol>"
                + "".join(
                    f"<li>{render_inline(item, source_file, page_dir)}</li>" for item in items[1]
                )
                + "</ol>"
            )
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        blocks.append("<p>" + render_inline(" ".join(para), source_file, page_dir) + "</p>")
    return "\n".join(blocks)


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


def _block_start(line: str) -> bool:
    if re.match(r"^(#{1,6})\s+", line):
        return True
    if line.lstrip().startswith("|"):
        return True
    if re.match(r"^\s*>\s?", line):
        return True
    if re.match(r"^\s*[-*]\s+", line):
        return True
    if re.match(r"^\s*\d+\.\s+", line):
        return True
    if re.match(r"^ {0,3}(-{3,}|\*{3,}|_{3,})\s*$", line):
        return True
    return False


def essay_body_html(rel: str, page_dir: str, skip_title: bool, skip_dek: bool) -> str:
    text = read_src(rel).replace("\r\n", "\n").strip("\n")
    lines = text.split("\n")
    idx = 0
    if skip_title and lines and lines[0].startswith("#"):
        idx = 1
        if idx < len(lines) and not lines[idx].strip():
            idx += 1
    if skip_dek and idx < len(lines) and lines[idx].startswith("*") and lines[idx].endswith("*"):
        idx += 1
        if idx < len(lines) and not lines[idx].strip():
            idx += 1
    body = "\n".join(lines[idx:])
    return render_md(body, rel, page_dir, "essay")


def prose_html(rel: str, page_dir: str) -> str:
    return render_md(read_src(rel), rel, page_dir, Path(rel).stem)


def cnav(page: str) -> str:
    """Companion nav. Same labels on every Issue 39 surface."""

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
    author = sep.join([item("essay", AUTHOR_WEB, "The essay"), f'<a href="{AUTHOR_AUDIO}">Audio companion</a>', item("author-audit", rel["author-audit"], "The audit")])
    machine = sep.join([item("machine-essay", rel["machine-essay"], "The essay"), f'<a href="{MACHINE_AUDIO}">Audio companion</a>', item("machine-audit", rel["machine-audit"], "The audit")])
    source = item("source", SOURCE_WEB, "The piece")
    convo = item("development", rel["development"], "The conversation behind this")
    return (
        f'<nav class="cnav {{klass}}" aria-label="Issue 39 companions"><dl>'
        f"<dt>The author&rsquo;s</dt><dd>{author}</dd>"
        f"<dt>The machine&rsquo;s</dt><dd>{machine}</dd>"
        f"<dt>Source material</dt><dd>{source}</dd>"
        f"<dt>Both, verbatim</dt><dd>{convo}</dd>"
        f"</dl></nav>"
    )


def nav_top(page: str) -> str:
    return cnav(page).replace("{klass}", "top")


def nav_bottom(page: str) -> str:
    return cnav(page).replace("{klass}", "")


PREP_NOTE = (
    "<p><strong>The essay companions are live.</strong> "
    "Signal &amp; Noise web pull request 125 was merged November 29, 2026, 10:22:43 PM PST, "
    f"commit <code>{WEB_MERGE}</code>. "
    "Rechecked for this record at about 10:26 PM PST: each of the three pages returned HTTP 200, "
    "and the essay text on each live page rebuilds to its freeze hash. "
    "The source page reproduces the published brain dump, written without AI, typo kept. "
    "This audit record is the inspection surface for those live pages.</p>"
)

AUDIO_NOTE = (
    "<p><strong>Audio companions are published Spotify episodes.</strong> "
    "These are plain canonical links. This record does not embed a player and does not store audio files. "
    f'<a href="{AUTHOR_AUDIO}">{html.escape(AUTHOR_TITLE)}</a>. '
    "oEmbed, the canonical page, the embed, and a headless browser load each returned that title on November 29, 2026, about 10:50 PM PST. "
    "The embed duration field is 281527 ms, which rounds to 4:42. "
    f'<a href="{MACHINE_AUDIO}">{html.escape(MACHINE_TITLE)}</a>. '
    "oEmbed, the canonical page, the embed, and a headless browser load each returned that title at the same time. "
    "The embed duration field is 261256 ms, which rounds to 4:21. "
    "Both narrations are xAI eve voice at 1.5&times;: title, dek, and the full frozen text, with no added intro or outro. "
    "As in Issue 38, the machine essay&rsquo;s question-provenance note is on the page and is not spoken. "
    "The reported API total does not include text-to-speech charges, which the service did not report, and none are added here.</p>"
)

LIVE_MARK = "The essay companions are live."

RULING_BLOCK = f"""<div class="callout coral" id="ruling"><p>{html.escape(STATUS)}</p>
<ul>
<li>Author freeze <code>author-essay-FROZEN.md</code>, sha256 <code>{AUTHOR_HASH}</code>. Muse Wonder is the base; GPT-6.2 Astra contributed the shorts-and-memes beat; Gemini 4 Neon contributed the title and dek; the author made the wording edits in the freeze. Artistic-license personal details stay in the essay at the author&rsquo;s request.</li>
<li>Machine freeze <code>machine-essay-FROZEN-v1.0</code>, sha256 <code>{MACHINE_HASH}</code>. It is Claude Fable 5.2&rsquo;s essay, unchanged. Its bytes match machine alternative 01.</li>
<li>Official Stage C critics were GPT-6.2 Sol (reasoning medium) and Gemini 4 Neon (reasoning medium). Kimi K3 and Claude Opus 4.1 were run first and are kept only as supplementary, clearly labeled, and are not official Stage C.</li>
<li>Source checks and Stage C objections live only in this audit; the newsletter pages carry no corrective note above either essay. None is blocking under the floor definition, and none is described as a pass.</li>
<li>Audio companions are the two published Spotify episode links in the navigation. This repository does not store an audio file.</li>
<li>The dual audit, Stage C synthesis and execution method were written before publication. Their pre-publication status sentences are historical. The rulings closed those choices; they did not withdraw any finding.</li>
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
    ".src-mix{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65}"
)


def source_material_html() -> str:
    text = read_src("essays/source-material-PUBLIC.md")
    legend = (
        '<div class="src-legend" role="note" aria-label="Legend">'
        '<p><span class="src-key src-key-h">Author</span> Everything here was written by the author, without AI.</p>'
        "<p>There is no AI research text in this source. The brain dump is entirely the author&rsquo;s own writing.</p></div>"
    )
    return legend + f'<div class="src-mix">{html.escape(text, quote=False)}</div>' + (
        f"<p class=\"meta\">{words(text)} words. Verbatim, typos kept. "
        f"sha256 of the published text <code>{SOURCE_MATERIAL_HASH}</code>.</p>"
    )


def provenance_aside(prefix: str) -> str:
    qs = "".join(f'<p class="provenance-question">{html.escape(q)}</p>' for q in QUESTIONS)
    return (
        '<aside class="provenance" aria-label="Origin of this machine essay">'
        '<p class="provenance-label">The question given to the AI:</p>'
        f"{qs}"
        "<p>This question, in the author&rsquo;s own words, is the substantive prompt. "
        "The same message also asked for an essay of roughly 900 to 1,300 words with a title and a one-line dek, "
        "and no section headers or bullet lists. "
        f'<a href="{prefix}development/#machine-question">Full prompt</a>. '
        "Four identical requests contained none of the author&rsquo;s brain dump, links or drafts "
        f'(<a href="{prefix}source/metadata/isolation.json">isolation record</a>). '
        "Grok Bot recommended this essay and the author approved it; it is unchanged.</p>"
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
    sources = prose_html("audit/sources/SOURCE-LOG.md", page)
    credits = prose_html("metadata/CREDITS.md", page)
    rulings = prose_html("RULINGS.md", page)
    leg_a = prose_html("audit/stage-c/humanai-leg-a-gpt-6.2-sol.md", page)
    leg_b = prose_html("audit/stage-c/humanai-leg-b-gemini-4-neon.md", page)
    supp_a = prose_html("audit/stage-c/supplementary-humanai-leg-a-kimi-k3.md", page)
    supp_b = prose_html("audit/stage-c/supplementary-humanai-leg-b-claude-opus-4.1.md", page)
    author_words = words(read_src("essays/author-essay-FROZEN.md"))
    machine_words = words(read_src("essays/machine-essay-FROZEN-v1.0.md"))
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Audit for Signal &amp; Noise Issue 39, {html.escape(AUTHOR_TITLE)}: source checks on the tutoring studies, official Stage C objections, and a full audit of the machine essay. Rulings confirmed. Essay companions are live.">
  <title>Issue 39 Audit - {html.escape(AUTHOR_TITLE)}</title>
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 39 &middot; November 29, 2026 &middot; Synthia Cipher</p></div>
          <h1 class="page-title">{html.escape(AUTHOR_TITLE)}</h1>
          <p class="lede">Audit for Issue 39. Intended issue date: November 29, 2026. Byline: Synthia Cipher. Companions: the <a href="{AUTHOR_WEB}">human/AI essay</a>, the <a href="{MACHINE_WEB}">machine essay</a>, and the <a href="{SOURCE_WEB}">source material</a>, which is the author&rsquo;s own brain dump, written without AI. Audio companions are linked above.</p>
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
            {PREP_NOTE}
            {AUDIO_NOTE}
            <div class="callout mint"><p><strong>Canonicality.</strong> The essay Signal &amp; Noise stands behind is Issue 39, <em>{html.escape(AUTHOR_TITLE)}</em>, by the author. This page is its audit, not a second edition and not a corrected essay. The fact checks live here, at the author&rsquo;s request, so the essay reads as the author chose. The machine essay, <a href="{MACHINE_WEB}">{html.escape(MACHINE_TITLE)}</a>, is a companion; its inspection copy is <a href="machine-version/">on this record</a>. Author freeze sha256 <code>{AUTHOR_HASH}</code> ({author_words} whitespace-delimited words in the Markdown file, title and dek included). Machine freeze sha256 <code>{MACHINE_HASH}</code> ({machine_words} whitespace-delimited words, title and dek included).</p></div>
            {RULING_BLOCK}
          </section>
          <section class="content-section" id="assembly">
            <h2>How the author essay was assembled</h2>
            <p>Four models received the author&rsquo;s editorial prompt with the brain dump. The author chose Muse Wonder as the base, borrowed Gemini 4 Neon&rsquo;s title and dek, and asked to keep Astra&rsquo;s shorts-and-memes beat, along with Muse&rsquo;s invented personal details as artistic license. A redline followed. The frozen author essay is that merge plus the author&rsquo;s wording edits; a Fable Dilettanti paragraph considered in the redline was cut. See <a href="development/#decision">the development record</a>.</p>
            <p>The machine essay was not assembled. Four models received the same question and format instructions, with no source and no author essay. Claude Fable 5.2&rsquo;s essay is published unchanged. GPT-6.2 Astra, Gemini 4 Neon and Muse Wonder are the alternatives.</p>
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
            <h2 id="stage-c-author-sol">Official Stage C raw return — author essay, GPT-6.2 Sol</h2>
            <p>Official critic text, not a finding that every objection landed. Dispositions are in the synthesis above. GPT-6.2 Sol (<code>openai/gpt-6.2-sol</code>, reasoning medium). The critic saw the frozen author essay.</p>
            {leg_a}
            <h2 id="stage-c-author-neon">Official Stage C raw return — author essay, Gemini 4 Neon</h2>
            <p>Official critic text. Gemini 4 Neon (<code>google/gemini-4-neon</code>, reasoning medium).</p>
            {leg_b}
            <h2 id="stage-c-author-supplementary">Supplementary Stage C — author essay (not official)</h2>
            <p>These two returns were run first, on the prior-issue slate, before the owner changed the official models. They are kept for the record only and are not official Stage C. Kimi K3 (reasoning high) and Claude Opus 4.1.</p>
            {supp_a}
            {supp_b}
          </section>
          <section class="content-section" id="sources">
            <h2>Source log</h2>
            {sources}
          </section>
          <section class="content-section" id="credits">
            <h2>Credits and cost</h2>
            <p>Actual API-reported total <strong>${COST_TOTAL}</strong> across twelve paid calls, with no retries. The audit itself cost ${AUDIT_COST}. Figures are API usage reports, not a reconciled card statement.</p>
            {credits}
            <p>Per-run ledger: <a href="source/metadata/costs.json">costs.json</a>. Isolation check: <a href="source/metadata/isolation.json">isolation.json</a>.</p>
          </section>
          <section class="content-section" id="source-material">
            <h2>Source material</h2>
            <p>This issue&rsquo;s source is the author&rsquo;s raw brain dump, written without AI. By the author&rsquo;s own account it is intuition, not research. The newsletter page is <a href="{SOURCE_WEB}">Source material — Issue 39</a>. The published file is <a href="source/essays/source-material-PUBLIC.md">source-material-PUBLIC.md</a>: verbatim, except that a private link is replaced by [private link removed] and tracking parameters are removed from the two X links. The development record renders it in full.</p>
          </section>
          <section class="content-section" id="closing">
            <div class="callout mint"><p>What this audit did: it logged the source checks and official Stage C objections, clearly labeled the supplementary (not official) Kimi K3 and Claude Opus 4.1 returns, and recorded the ${COST_TOTAL} cost. It did not certify the essays.</p></div>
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
    body = essay_body_html("essays/machine-essay-FROZEN-v1.0.md", "machine-version", True, True)
    dek_attr = html.escape(MACHINE_DEK, quote=True)
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{html.escape(MACHINE_TITLE)}: the machine essay for Signal &amp; Noise Issue 39, inspection copy of freeze machine-essay-FROZEN-v1.0.">
  <title>The Machine's Version - {html.escape(MACHINE_TITLE)}</title>
  <meta property="og:site_name" content="Signal &amp; Noise">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{html.escape(MACHINE_TITLE, quote=True)}">
  <meta property="og:description" content="{dek_attr}">
  <meta property="og:url" content="https://scipher888.github.io/signal-noise-audit-snapshot/issues/issue-039/machine-version/">
  <meta property="og:image" content="https://www.signalandnoise.email/assets/preview.png?v=09b48f76">
  <meta name="twitter:card" content="summary_large_image">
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 39 &middot; November 29, 2026 &middot; The machine&rsquo;s version</p></div>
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
            <div class="callout"><p><strong>About this piece.</strong> This is a machine essay. It is not a second front door, and it is not a correction of the author&rsquo;s essay. Signal &amp; Noise stands behind the human/AI essay <a href="{AUTHOR_WEB}"><em>{html.escape(AUTHOR_TITLE)}</em></a>. This page is the inspection copy of freeze <code>machine-essay-FROZEN-v1.0</code>. Findings live on <a href="audit/">its audit</a>. The development record is <a href="../development/">the conversation behind this</a>. The newsletter page is <a href="{MACHINE_WEB}">{html.escape(MACHINE_TITLE)}</a>.</p></div>
            <div class="callout">{PREP_NOTE}<p>{html.escape(RULING)} The newsletter page is live and matches this freeze. The text below is the freeze, with the Markdown heading and dek markers removed and no other wording change.</p></div>
            {body}
            <div class="callout"><p><strong>Attribution.</strong> Machine essay. Written by Claude Fable 5.2 (<code>anthropic/claude-fable-5.2</code> via OpenRouter, reasoning effort max, max_tokens 48,000) from the question and format instructions alone, in one single-turn run that finished on its first attempt. Grok Bot recommended it from four isolated generations, the author approved it, and nobody edited it. Run cost $1.656800. Freeze sha256 <code>{MACHINE_HASH}</code>. GPT-6.2 Astra, Gemini 4 Neon and Muse Wonder each wrote a separate answer; those are in <a href="../development/#alternatives">the development record</a>.</p></div>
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
    credits = prose_html("metadata/CREDITS.md", page)
    leg_a = prose_html("audit/stage-c/machine-leg-a-gpt-6.2-sol.md", page)
    leg_b = prose_html("audit/stage-c/machine-leg-b-gemini-4-neon.md", page)
    supp_a = prose_html("audit/stage-c/supplementary-machine-leg-a-kimi-k3.md", page)
    supp_b = prose_html("audit/stage-c/supplementary-machine-leg-b-claude-opus-4.1.md", page)
    sources = prose_html("audit/sources/SOURCE-LOG.md", page)
    return f"""<!doctype html>
<html lang="en">
<head>
  <link rel="icon" href="../../../../favicon.ico">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Machine audit for Signal &amp; Noise Issue 39, {html.escape(MACHINE_TITLE)}. Every named study checked; no floor defects.">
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 39 &middot; November 29, 2026 &middot; Machine&rsquo;s version</p></div>
          <h1 class="page-title">{html.escape(MACHINE_TITLE)}</h1>
          <p class="lede">Machine audit for Issue 39 (November 29, 2026). Companions: the <a href="{MACHINE_WEB}">machine essay</a> (<a href="../">inspection copy</a>), the <a href="{AUTHOR_WEB}">human/AI essay</a> (<a href="../../">its audit</a>), and the <a href="{SOURCE_WEB}">source material</a> written without AI.</p>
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
            {PREP_NOTE}
            {AUDIO_NOTE}
            <div class="callout mint"><p><strong>Canonicality.</strong> This page audits the machine essay. The essay Signal &amp; Noise stands behind is the human/AI Issue 39, <a href="{AUTHOR_WEB}"><em>{html.escape(AUTHOR_TITLE)}</em></a>, by the author. The machine landing is freeze <code>machine-essay-FROZEN-v1.0</code> (sha256 <code>{MACHINE_HASH}</code>). The inspection copy is <a href="../">on this record</a>. The author audit is <a href="../../">here</a>. The development record is <a href="../../development/">the conversation behind this</a>.</p></div>
            {RULING_BLOCK}
          </section>
          <section class="content-section" id="audit">
            <h2>Dual audit</h2>
            <p>Machine findings are M1&ndash;M9. Author findings A1&ndash;A10 are in the same document, so neither set is filed only on the other page.</p>
            {audit}
          </section>
          <section class="content-section" id="stage-c">
            <h2>Stage C synthesis</h2>
            {synthesis}
            <h2 id="stage-c-machine-sol">Official Stage C raw return — machine essay, GPT-6.2 Sol</h2>
            <p>Official critic text. Dispositions are in the synthesis. GPT-6.2 Sol (<code>openai/gpt-6.2-sol</code>, reasoning medium).</p>
            {leg_a}
            <h2 id="stage-c-machine-neon">Official Stage C raw return — machine essay, Gemini 4 Neon</h2>
            <p>Official critic text. Gemini 4 Neon (<code>google/gemini-4-neon</code>, reasoning medium).</p>
            {leg_b}
            <h2 id="stage-c-machine-supplementary">Supplementary Stage C — machine essay (not official)</h2>
            <p>These two returns were run first, on the prior-issue slate, before the owner changed the official models. They are kept for the record only and are not official Stage C. Kimi K3 (reasoning high) and Claude Opus 4.1.</p>
            {supp_a}
            {supp_b}
          </section>
          <section class="content-section" id="sources">
            <h2>Source log</h2>
            {sources}
          </section>
          <section class="content-section" id="credits">
            <h2>Credits and cost</h2>
            <p>Actual API-reported total <strong>${COST_TOTAL}</strong>. The selected machine run cost $1.656800. The critics of this freeze cost $0.040926 (Kimi K3) and $0.084315 (Claude Opus 4.1).</p>
            {credits}
            <p><a href="../">The machine essay on this record</a> · <a href="../../development/">the development record</a> · <a href="../../">the author audit</a>.</p>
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
            f"<li><a href=\"{html.escape(href, quote=True)}\"><code>{html.escape(rel)}</code></a> "
            f"({path.stat().st_size} bytes, sha256 {sha256(path)[:16]}…)</li>"
        )
    return "<ul>" + "\n".join(rows) + "</ul>"


DECISION_QUOTES = {
    'request': 'For the machine only essay, let’s use the following question: “Can AI actually make learning and keeping up with complicated, boring subjects fun? If so, how?”',
    'claim_script': "Yes, let's include a claim-checking script.",
    'link_gpt_neon': 'Can you provide a link to the human author/AI GPT and Neon essays here too?',
    'link_gpt': 'Oh, and the GPT human/author essay please.',
    'link_fable': "Sorry, meant the Claude fable human/AI essay (since you already linked GPT's)",
    'selection': "Agree with Muse for the human/AI essay. Muses' inventions are close enough to reality I think we can leave them (artistic license). If it doesn't break anything, let's also include (from the borrowings you mentioned) - • Fables short take on 18th-century Society of Dilettanti • Astra's beat on making shorts and memes. Also, let's tweak the following: Borrow Title: In praise of the AI Dilettante. Change 'something I could not have built two years ago' to 'something I could not have built without AI'. Change 'Al is ushering in the age of the dilettante - and we should stop treating that word as an insult.' to something closer to: Al is ushering in the age of the dilettante - in the very best sense of this word. Change 'Rational people opted out.' to something closer to 'Rational people sometimes opt out.'",
    'cut_fable': 'Let’s cut Fable’s short take (excellent but ruins the flow). And change “But the answer is not to sneer at dilettantism. It is to practice it honestly. The good dilettante knows exactly what they are: an amateur in the original sense, someone motivated by love or curiosity rather than profession.” To “But the good dilettante knows exactly what they are: an amateur in the original sense, someone motivated by love or curiosity rather than profession.” and see where our word count is.',
    'spoils_weakens': 'Let’s just change “spoils” to “weakens” in this part: “Here is the detail that spoils my efficiency pitch:” And lock it as-is despite being a little over the limit.',
    'proceed': 'Excellent. Please proceed.',
    'verify_models': 'Wait, can you verify these are the models still running out audits?',
    'use_sol_neon': 'Let’s use GPT 6.2 Sol (med) and Gemini Neon (med)  the audits…',
    'sol_supervision': 'I should have updated you, but GPT 6.2 Sol can be excellent (with supervision) and auditing is one of its strong points….',
    'ruling_a': 'Ruling A for both essays',
}

AUTHOR_LABEL = "The author"
GROK = "Grok Bot · editor"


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


def _human(when: str, body: str, described: bool = False, anchor: str | None = None) -> str:
    cls = "turn human described" if described else "turn human"
    aid = f' id="{anchor}"' if anchor else ""
    label = f"{AUTHOR_LABEL} · {when}"
    return f'<div class="{cls}"{aid} role="group" aria-label="{html.escape(label, quote=True)}"><div class="who">{html.escape(label)}</div><div class="bubble-text">{body}</div></div>'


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
    parts.append('<div class="day">Sunday, November 29, 2026 · times PT</div>')
    parts.append(_human(
        "issue request · about 7:46 PM",
        "<p class=\"ctx\">One message. A greeting at the top of the message is omitted here. Verbatim excerpt of the machine-only instruction:</p>"
        + "<blockquote>" + _esc_quote(DECISION_QUOTES["request"]) + "</blockquote>"
        + "<p class=\"ctx\">The same message carried the brain dump and the usual editorial prompt:</p>"
        + _artifact("Source material: the author’s brain dump, all written without AI",
                    "<div id=\"source-material\"></div>" + source_material_html())
        + _artifact("Editorial prompt (verbatim)", P("development/editorial-prompt.md"), "editorial-prompt")
        + _artifact("Machine-only question (verbatim)", P("development/machine-question-VERBATIM.md")),
        anchor="request",
    ))
    parts.append(_step(
        "Grok Bot preserved the source byte for byte, typographic errors included. "
        f'Four isolated single-turn requests, identical <a href="{src("development/submitted-prompt.md")}">submitted prompt</a> '
        "(editorial prompt + brain dump), no tools, no retries. max_tokens 48,000 for Claude Fable 5.2 and 32,000 for the others. "
        "Gemini 4 Neon ran at reasoning xhigh; the others at max.",
        block=True, anchor="submitted-prompt"))
    drafts = [
        ("author-fable", "Claude Fable 5.2 · reasoning max", "“AI Won't Make You an Expert. It Will Make You a Dilettante. Good.” · 1,025 words · $1.142424", "development/author-alternatives/01-claude-fable-5.2.md"),
        ("author-astra", "GPT-6.2 Astra · reasoning max", "“The Age of the Honest Dilettante” · 881 words · $0.928640", "development/author-alternatives/02-gpt-6.2-astra.md"),
        ("author-neon", "Gemini 4 Neon · reasoning xhigh", "“In Praise of the AI Dilettante” · 1,017 words · $0.139053", "development/author-alternatives/03-gemini-4-neon.md"),
        ("author-muse", "Muse Wonder · reasoning max", "“AI Won't Make You an Expert. That's the Point.” · 1,175 words · $0.244140", "development/author-alternatives/04-muse-wonder.md"),
    ]
    for anchor, who, meta, rel in drafts:
        parts.append(_ai(who + " · author-assist draft",
                         f'<p class="meta-line">{html.escape(meta)}</p>' + _artifact("Full output as returned", P(rel), anchor)))
    parts.append(_ai(GROK + " · author recommendation",
                     "<p>Recommended Muse Wonder as the author base, with optional insertions from the other drafts.</p>"
                     + _artifact("Author comparison (as written, before selection)", P("development/author-comparison.md"), "author-comparison")))
    parts.append(_step(
        "Machine prompt = the author’s question verbatim + the Issue 37 format paragraph without its ranking sentence (title and dek, no headers or lists). "
        f'One message, no system prompt, no tools, no brain dump, no links, no drafts (<a href="{src("metadata/isolation.json")}">isolation record</a>).'
        + _artifact("Full machine prompt as sent", P("development/machine-question.md"), "machine-question"),
        block=True, anchor="alternatives"))
    machine = [
        ("machine-fable", "Claude Fable 5.2 · reasoning max", "“The Tutor Who Never Sighs” · 1,234 words · $1.177480 · selected unchanged; same bytes as the freeze", "development/machine-alternatives/01-claude-fable-5.2.md"),
        ("machine-astra", "GPT-6.2 Astra · reasoning max", "“The Pleasure of Having a Hunch” · 951 words · $0.470624", "development/machine-alternatives/02-gpt-6.2-astra.md"),
        ("machine-neon", "Gemini 4 Neon · reasoning xhigh", "“The Hidden Drama of Boring Subjects” · 1,166 words · $0.274758", "development/machine-alternatives/03-gemini-4-neon.md"),
        ("machine-muse", "Muse Wonder · reasoning max", "“The Tutor Who Never Gets Tired of Your Questions” · 1,202 words · $0.135388", "development/machine-alternatives/04-muse-wonder.md"),
    ]
    for anchor, who, meta, rel in machine:
        parts.append(_ai(who + " · machine-only essay",
                         f'<p class="meta-line">{html.escape(meta)}</p>' + _artifact("Full essay as returned", P(rel), anchor)))
    parts.append(_ai(GROK + " · machine recommendation",
                     "<p>Recommended Claude Fable 5.2, unchanged.</p>"
                     + _artifact("Recommendation note", P("development/machine-comparison.md"), "machine-comparison")))
    parts.append(_human("follow-up · after the drafts", _esc_quote(DECISION_QUOTES["claim_script"])))
    parts.append(_human("follow-up · after the drafts", _esc_quote(DECISION_QUOTES["link_gpt_neon"])))
    parts.append(_human("follow-up · after the drafts", _esc_quote(DECISION_QUOTES["link_gpt"])))
    parts.append(_human("follow-up · after the drafts", _esc_quote(DECISION_QUOTES["link_fable"])))
    parts.append(_human("selection · about 9:12 PM", _esc_quote(DECISION_QUOTES["selection"]), anchor="selection"))
    parts.append(_ai(GROK + " · redline",
                     _esc_quote('Merged draft at 1,339 words (139 over cap); "in the very best sense of the word"; "Rational people sometimes opted out" (past tense kept); Dilettanti facts: 1734 conventional, Walpole wrote "in Italy". Suggested three trims.')
                     + _artifact("Merged redline (clean)", P("development/revision-history/muse-merged-v1.md"), "revisions")
                     + _artifact("Merged redline (marked)", P("development/revision-history/muse-merged-v1-redline.md"), "rev-redline")))
    parts.append(_human("redline review · after 9:12 PM", _esc_quote(DECISION_QUOTES["cut_fable"])))
    parts.append(_ai(GROK + " · redline edits", _esc_quote('Both edits in; 1,233 words, 33 over. Offered small trims or leaving it slightly over.')))
    parts.append(_human("lock request · about 9:31 PM", _esc_quote(DECISION_QUOTES["spoils_weakens"])))
    parts.append(_ai(GROK + " · freeze", _esc_quote('Locked at 1,233 words with sha256 fingerprint; machine essay (Fable 5.2) locked unchanged. Audit next on go-ahead.')))
    parts.append(_human("approval · about 9:31 PM", _esc_quote(DECISION_QUOTES["proceed"]), anchor="approval"))
    parts.append(_step(
        f"<b>Author essay frozen</b> about 9:31 PM, 1,233 words of body, sha256 <code>{AUTHOR_HASH}</code>. "
        f"<b>Machine essay frozen</b>, byte-identical to the model output, sha256 <code>{MACHINE_HASH}</code>."
        + _artifact("Frozen author essay", P("essays/author-essay-FROZEN.md"), "freeze"),
        block=True))
    parts.append(_human("Stage C models · about 9:34 PM", _esc_quote(DECISION_QUOTES["verify_models"]), anchor="stage-c-models"))
    parts.append(_ai(GROK + " · Stage C slate", _esc_quote('Confirmed Issue 38 used Kimi K3 (high) and Claude Opus 4.1; offered a newer critic.')))
    parts.append(_human("Stage C models · about 9:34 PM", _esc_quote(DECISION_QUOTES["use_sol_neon"])))
    parts.append(_human("Stage C models · about 9:34 PM", _esc_quote(DECISION_QUOTES["sol_supervision"])))
    parts.append(_step("Kimi K3 and Claude Opus 4.1 had already returned, four legs in all. Those returns were kept, clearly labeled supplementary, and are not official Stage C."))
    official = [
        ("GPT-6.2 Sol · reasoning medium · official critic of the author essay", "audit/stage-c/humanai-leg-a-gpt-6.2-sol.md"),
        ("Gemini 4 Neon · reasoning medium · official critic of the author essay", "audit/stage-c/humanai-leg-b-gemini-4-neon.md"),
        ("GPT-6.2 Sol · reasoning medium · official critic of the machine essay", "audit/stage-c/machine-leg-a-gpt-6.2-sol.md"),
        ("Gemini 4 Neon · reasoning medium · official critic of the machine essay", "audit/stage-c/machine-leg-b-gemini-4-neon.md"),
    ]
    for who, rel in official:
        parts.append(_ai(who, _artifact("Objections as returned", P(rel))))
    supp = [
        ("Kimi K3 · reasoning high · supplementary critic of the author essay (not official)", "audit/stage-c/supplementary-humanai-leg-a-kimi-k3.md"),
        ("Claude Opus 4.1 · supplementary critic of the author essay (not official)", "audit/stage-c/supplementary-humanai-leg-b-claude-opus-4.1.md"),
        ("Kimi K3 · reasoning high · supplementary critic of the machine essay (not official)", "audit/stage-c/supplementary-machine-leg-a-kimi-k3.md"),
        ("Claude Opus 4.1 · supplementary critic of the machine essay (not official)", "audit/stage-c/supplementary-machine-leg-b-claude-opus-4.1.md"),
    ]
    for who, rel in supp:
        parts.append(_ai(who, _artifact("Supplementary objections as returned (not official)", P(rel))))
    parts.append(_step(f"Official Stage C: four calls, each critic shown one freeze; ${AUDIT_COST}, no retries. Findings stay in the audit, not the essays. Grok Bot prepared the source checks and this record."))
    parts.append(_ai(GROK + " · audit", _esc_quote('Audit complete: no fabrications; recommended Ruling A for both.')))
    parts.append(_human("rulings · 9:54 PM", _esc_quote(DECISION_QUOTES["ruling_a"]), anchor="rulings-message"))
    parts.append(_step("Grok Bot opened this audit record and the newsletter pages as pull requests. The author merged them (audit PR 58 at 10:22:28 PM PST; web PR 125 at 10:22:43 PM PST)."))
    parts.append(_step("Grok Bot rendered both essays as local listening copies (xAI eve voice, 1.5&times;). The author listened, approved them, and published both on Spotify. Audio companions are linked from both essays."))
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
  <meta name="description" content="Extended Development Record for Signal &amp; Noise Issue 39, {html.escape(AUTHOR_TITLE)}: verbatim author turns, all eight isolated model drafts, revision history, and Stage C audits.">
  <title>Extended Development Record - {html.escape(AUTHOR_TITLE)}</title>
  <link rel="stylesheet" href="../../../assets/styles.css?v={CSS_V}">
  <link rel="stylesheet" href="../../../assets/sn-header.css">
  <link rel="stylesheet" href="../../edr-chat.css">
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 39 &middot; November 29, 2026 &middot; Extended Development Record</p></div>
          <h1 class="page-title">Extended Development Record &mdash; {html.escape(AUTHOR_TITLE)}</h1>
          <p class="lede">Issue 39, November 29, 2026. The conversation behind both essays, start to finish: what the author said, what each model returned, and what the editor did. The essay companions are live. Audio companions are linked above.</p>
          {nav_top("development")}
        </div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="shell reading-layout">
        <article class="reading-content issue-record-content">
          <section class="content-section" id="overview">
            <div class="frame"><span class="frame-name">Read first &mdash; what this record is</span>
              <p>Issue 39 is two essays and a source page. The human/AI essay is a Muse Wonder base with a GPT-6.2 Astra shorts-and-memes beat, a Gemini 4 Neon title and dek, and the author&rsquo;s wording edits. The machine essay is Claude Fable 5.2&rsquo;s answer to the author&rsquo;s question, unchanged; none of the machine runs saw the author&rsquo;s brain dump. Official Stage C critics were GPT-6.2 Sol and Gemini 4 Neon, each at reasoning medium, each shown one freeze. Kimi K3 and Claude Opus 4.1 were run first and are kept only as supplementary.</p>
              {PREP_NOTE}
              {AUDIO_NOTE}
              <p>{html.escape(STATUS)}</p>
              <p><strong>Coverage.</strong> The author&rsquo;s later turns in this record are quoted verbatim, typographic errors included. The issue request quotes a verbatim excerpt of the machine-only instruction; the greeting at the top of that message is omitted. Model turns are the full outputs as returned. Grok Bot&rsquo;s turns are its delivered artifacts and a condensed summary of each; its full chat replies are not reproduced. Exact assistant timestamps are not available. This record shows process and constraint. It does not prove the essays.</p>
            </div>
            <div class="chat-legend" aria-label="Legend">
              <span><i class="k-human" aria-hidden="true"></i> Right, blue: <b>the author</b></span>
              <span><i class="k-ai" aria-hidden="true"></i> Left, grey: <b>AI</b>, labeled by model (Fable, Astra, Gemini, Muse, Sol, Neon, and, where supplementary, Kimi or Opus) or Grok Bot</span>
              <span><i class="k-note" aria-hidden="true"></i> Centre: process steps (runs, freezes, hashes, audits)</span>
              <span>The source material is all the author&rsquo;s own text</span>
            </div>
          </section>
          <section class="content-section" id="conversation">
            <h2>The conversation, start to finish</h2>
            <p class="meta">Long artifacts are collapsed; open any of them to read the full text. Printing expands them all.</p>
            {thread}
          </section>
          <section class="content-section" id="decision-record">
            <h2>Reference</h2>
            <div class="frame" id="decision"><span class="frame-name">Decision record: decisions, runs, revisions, costs</span>
              {decision}
            </div>
            <div class="frame" id="credits"><span class="frame-name">Credits, cost, isolation</span>
              <p>Actual API-reported total <strong>${COST_TOTAL}</strong>.</p>
              {credits}
              <h3>costs.json</h3>
              <pre class="seed">{costs}</pre>
              <h3>isolation.json</h3>
              <pre class="seed">{isolation}</pre>
              <p>The request and result files linked below are scrubbed. They keep message text, model output, and usage. They are not byte-original API envelopes. Hashes of these public files are not hashes of the private originals.</p>
            </div>
          </section>
          <section class="content-section" id="files">
            <h2>Source files</h2>
            <p class="meta">Every public file for Issue 39.</p>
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


INDEX_ROW = """          <article class="issue-row" data-issue-row data-status="complete" data-search="39 issue 39 in praise of the ai dilettante the tutor who never sighs dilettante tutoring bloom kestin bastani source material rulings confirmed companions live audio companion spotify machine companion machine-version issue-039-source-material">
            <div class="issue-index">39</div>
            <div class="issue-copy"><a href="https://scipher888.github.io/signal-noise-audit-snapshot/issues/issue-039/">In Praise of the AI Dilettante</a></div>
          </article>
"""


def sync_issue_count(text: str) -> str:
    """Set the "N issues shown" line to the number of issue rows actually listed."""
    rows = text.count("data-issue-row")
    return re.sub(r">\d+ issues shown<", f">{rows} issues shown<", text)


def index_lists_issue(index: str, number: int) -> bool:
    """True when the index links this issue once and its count matches the rows (never fewer than this issue)."""
    shown = re.search(r">(\d+) issues shown<", index)
    rows = index.count("data-issue-row")
    return (
        index.count(f"issues/issue-{number:03d}/\"") == 1
        and shown is not None
        and int(shown.group(1)) == rows
        and rows >= number
    )


def patch_index() -> None:
    text = ISSUES_INDEX.read_text(encoding="utf-8")
    # issue count is derived from the rows below (sync_issue_count)
    if "issues/issue-039/" not in text:
        needle = '          <article class="issue-row" data-issue-row data-status="complete" data-search="38 issue 38'
        if needle not in text:
            raise SystemExit("issues index anchor for issue 38 not found")
        text = text.replace(needle, INDEX_ROW + needle, 1)
    else:
        text = re.sub(
            r'          <article class="issue-row" data-issue-row data-status="complete" data-search="39 issue 39.*?</article>\n',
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


def check_pages() -> None:
    verify_sources()
    blobs = {p: (ROOT / p).read_text(encoding="utf-8") for p in PAGES}
    author, machine, maudit, dev = (blobs[p] for p in PAGES)
    index = ISSUES_INDEX.read_text(encoding="utf-8")
    for name, blob in blobs.items():
        if re.search(r"\bJoel\b|\bTess\b", blob):
            raise SystemExit(f"private name in {name}")
        if "sk-or-" in blob or "OPENROUTER_API" in blob or "/Users/" in blob or "/workspace/" in blob or "/home/box" in blob:
            raise SystemExit(f"secret-like or local path in {name}")
        if "dropbox.com" in blob or "rlkey=" in blob or "&amp;s=46" in blob or "?a=" in blob:
            raise SystemExit(f"private link or tracking parameter in {name}")
        if blob.count(f'href="{AUTHOR_AUDIO}"') < 2 or blob.count(f'href="{MACHINE_AUDIO}"') < 2:
            raise SystemExit(f"audio companion links missing in {name}")
        if blob.count(">Audio companion</a>") != 4:
            raise SystemExit(f"expected four Audio companion links in {name}")
        if "open.spotify.com/embed" in blob or "spotify.com/episode/" in blob.replace(AUTHOR_AUDIO, "").replace(MACHINE_AUDIO, ""):
            raise SystemExit(f"non-canonical or embed Spotify URL in {name}")
        for stale_audio in ("No audio has been added", "No audio exists", "No audio.", "no audio companion", "Issue 39 has no audio"):
            if stale_audio in blob:
                raise SystemExit(f"stale no-audio wording {stale_audio!r} in {name}")
        for stale in ("Prepared, not published", "prepared for review", "Prepared for review", "do not resolve",
                      "unmerged Signal", "The newsletter page will be", "Publication waits for the author"):
            if stale in blob:
                raise SystemExit(f"stale status wording {stale!r} in {name}")
        if LIVE_MARK not in blob or WEB_MERGE not in blob or "Rulings confirmed November 29, 2026" not in blob:
            raise SystemExit(f"live-companion status missing in {name}")
        if blob.count("The conversation behind this") < 2 or blob.count("Source material") < 2:
            raise SystemExit(f"nav incomplete in {name}")
        if "Written without AI</dt>" in blob:
            raise SystemExit(f"wrong companion label in {name}")
    # machine essay: the exact question, outside and before the unchanged prose
    for q in QUESTIONS:
        if f'<p class="provenance-question">{html.escape(q)}</p>' not in machine:
            raise SystemExit("machine question not verbatim on inspection page")
    if machine.index("</aside>") > machine.index("Somewhere there is a person who reads accounting standards"):
        raise SystemExit("provenance aside must precede the essay")
    essay = read_src("essays/machine-essay-FROZEN-v1.0.md")
    for para in [p.strip() for p in essay.split("\n\n")]:
        if para.startswith("#") or para.startswith("*"):
            continue
        if html.escape(para, quote=False) not in machine and para not in machine:
            raise SystemExit("machine essay paragraph missing from inspection page")
    author_essay = read_src("essays/author-essay-FROZEN.md")
    dev_plain = html.unescape(re.sub(r"<[^>]+>", "", dev))
    for para in [p.strip() for p in author_essay.split("\n\n") if p.strip() and not p.startswith("#")]:
        plain = re.sub(r"\*([^*]+)\*", r"\1", para)
        if plain not in dev_plain:
            raise SystemExit("author freeze paragraph missing from development record")
    if "Welcome to the age of the dilettante" not in dev_plain or "Welcome to the age of the dilettante" not in html.unescape(author):
        raise SystemExit("current freeze wording missing")
    # source material: the rendered text equals the published file
    mix = re.search(r'<div class="src-mix">(.*?)</div>', dev, re.S).group(1)
    if html.unescape(re.sub(r"<[^>]+>", "", mix)) != read_src("essays/source-material-PUBLIC.md"):
        raise SystemExit("source material on development page is not verbatim")
    for token in ["Ruling A", "Bloom", "Harvard", "Pennsylvania", "did no such damage", "artistic license", "GPT-6.2 Sol", "supplementary"]:
        if token not in author or token not in maudit:
            raise SystemExit(f"finding {token} missing from an audit page")
    if "floor pass" in author.lower() or "floor pass" in maudit.lower():
        raise SystemExit("floor pass language slipped in")
    if "Editor&rsquo;s note: Under this newsletter" in author or "ednote" in author:
        raise SystemExit("an above-essay corrective note slipped back into the audit page")
    for blob in blobs.values():
        if re.search(r"\bt3\d\d[us]\d*\b|gen-\d{6,}", blob):
            raise SystemExit("internal message or generation id in a page")
    for anchor in ["author-fable", "author-astra", "author-neon", "author-muse", "machine-fable", "machine-astra", "machine-neon", "machine-muse", "machine-question", "revisions", "source-material", "alternatives", "decision", "freeze"]:
        if f'id="{anchor}"' not in dev:
            raise SystemExit(f"missing development section {anchor}")
    if "described, not verbatim" in dev or 'class="turn human described"' in dev:
        raise SystemExit("described-not-verbatim author turns remain on the development page")
    if re.search(r"\bSam\b", dev):
        raise SystemExit("teammate name on the development page")
    for token in [
        "a claim-checking script",
        "running out audits",
        "Muses' inventions",
        "Al is ushering",
        "Ruling A for both essays",
        "Excellent. Please proceed.",
    ]:
        if token not in html.unescape(dev):
            raise SystemExit(f"verbatim author wording missing from development page: {token}")
    if "281527" not in author or "261256" not in author:
        raise SystemExit("audio verification note missing from the author audit")
    if str(COST_TOTAL) not in author or str(COST_TOTAL) not in dev or AUDIT_COST not in author:
        raise SystemExit("cost missing")
    if not index_lists_issue(index, 39) or not index_lists_issue(index, 38):
        raise SystemExit("index not updated")
    missing = []
    page_paths = {(ROOT / p).resolve(): p for p in PAGES}
    for rel in PAGES:
        html_path = ROOT / rel
        for href in re.findall(r'(?:href|src)="([^"]+)"', blobs[rel]):
            href = html.unescape(href)
            if href.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            path_only, _, frag = href.partition("#")
            path_only = path_only.split("?", 1)[0]
            target = (html_path.parent / path_only).resolve() if path_only else html_path.resolve()
            # GitHub Pages serves no folder listings: a folder link needs an index.html.
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                missing.append(f"{rel} -> {href}")
                continue
            if frag and target in page_paths and f'id="{frag}"' not in blobs[page_paths[target]]:
                missing.append(f"{rel} -> {href} (no such anchor)")
    if missing:
        raise SystemExit("missing internal links:\n" + "\n".join(missing[:30]))
    print("issue 39 check ok")


def main() -> None:
    write_pages()
    if "--check" in sys.argv:
        before = {ROOT / p: (ROOT / p).read_bytes() for p in PAGES}
        before[ISSUES_INDEX] = ISSUES_INDEX.read_bytes()
        write_pages()
        for path, data in before.items():
            if path.read_bytes() != data:
                raise SystemExit(f"build is not idempotent: {path}")
    check_pages()


if __name__ == "__main__":
    main()
