#!/usr/bin/env python3
"""Rebuild Issue 43 audit pages from issues/issue-043/source.

Matches the Signal & Noise audit-snapshot design system, chat-bubble EDR,
derived index count, and strict hash / privacy / link / idempotency checks.

    python3 issues/issue-043/build.py
    python3 issues/issue-043/build.py --check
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

AUTHOR_HASH = "9a51b03977fb4318170e94f4ae7ac8061cc7d08bbd77ae9e7bbd6dc020f03557"
MACHINE_HASH = "8b780ea438652142255e017757f8fdca62f5897aff8beb48c52ac3bed9ea086b"
SOURCE_MATERIAL_HASH = "3fdb87bda988c08f3feeb1427dd1cb4b0261b7a389335453303f212a6d2c5750"
COST_TOTAL = Decimal("1.225388")
AUDIT_COST = "0.025247"

AUTHOR_WEB = "https://www.signalandnoise.email/p/there-is-no-ai-proof-career-take-the-license-anyway/"
MACHINE_WEB = "https://www.signalandnoise.email/p/rent-your-skills-own-your-ground/"
SOURCE_WEB = "https://www.signalandnoise.email/p/issue-043-source-material/"
AUTHOR_AUDIO = "https://open.spotify.com/episode/28D9bUeHPJGJnFBviyq0fk"
MACHINE_AUDIO = "https://open.spotify.com/episode/7qBzJ8lNAvCDNNYrkp8RPJ"
CSS_V = hashlib.sha256((REPO / "assets" / "styles.css").read_bytes()).hexdigest()[:8]
JS_V = hashlib.sha256((REPO / "assets" / "site.js").read_bytes()).hexdigest()[:8]
EDR_CSS_V = hashlib.sha256((REPO / "issues" / "edr-chat.css").read_bytes()).hexdigest()[:8]

AUTHOR_TITLE = "There Is No AI-Proof Career. Take the License Anyway."
AUTHOR_DEK = "Young people should use regulated work to buy ownership while the window is open, and start now on the parts of a life that no employer can lay off."
MACHINE_TITLE = "Rent Your Skills, Own Your Ground"
MACHINE_DEK = "When expertise expires quickly and licenses protect fewer seats, the durable career turns each temporary skill into trust, ownership, and the freedom to move."
QUESTIONS = (
    "At the dawn of the AI and robotics era, how should young people plan their careers and lives when almost no skill moat is permanent and even protected professions need fewer people?",
)

STATUS = (
    "Issue 43 disposition (December 29, 2026): Both final freezes passed the independent Ethical Floor "
    "check by GPT-6.2 Sol (low) on the first pass (FLOOR count: 0 on both legs). All ARGUMENT and SCOPE "
    "critiques live on these audit pages; both essays ship byte-identical to their final freezes "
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


def pre_transcript_html(rel: str) -> str:
    return f'<div class="src-mix">{html.escape(read_src(rel), quote=False)}</div>'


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
        f'<nav class="cnav {{klass}}" aria-label="Issue 43 companions"><dl>'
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
            f'<a href="{AUTHOR_AUDIO}">{html.escape(AUTHOR_TITLE)}</a> (5:27) and '
            f'<a href="{MACHINE_AUDIO}">{html.escape(MACHINE_TITLE)}</a> (6:41). '
            "Both narrations use xAI eve voice at ~1.0&times; natural speed, loudness-normalized.</p>"
        )
    return "<p><strong>Audio companions:</strong> Rendered in xAI <code>eve</code> voice at 1.0&times; natural speed (5:27 author, 6:41 machine); Spotify episode links pending publication.</p>"


CROSS_PICKS_BLOCK = """<div class="callout mint" id="cross-picks"><p><strong>Cross-Picks (Human vs. AI Taste Divergence &mdash; &ldquo;The Bitter Lesson&rdquo; Moment).</strong> Each essay came from four isolated OpenRouter candidates (Claude Opus 5.6, GPT-6.3 Astra, Gemini 4 Neon, Muse Wonder), and both sides independently chose <strong>Claude Opus 5.6</strong> as their structural spine:</p>
<ul>
<li><strong>Author essay:</strong> The human author chose <strong>Claude Opus 5.6</strong> as the base and added a closing phrase from <strong>Muse Wonder</strong>. Recorded before author selection, the AI editorial partner would have picked <strong>GPT-6.3 Astra</strong> (<em>Your Profession Can Survive AI Without You</em>) as the strongest single draft (<a href="development/#author-astra">read Astra&rsquo;s draft</a>).</li>
<li><strong>Machine essay:</strong> The isolated Machine Essay editor anchored on <strong>Claude Opus 5.6</strong> (<em>Rent Your Skills, Own Your Ground</em>) and wove in concrete mechanisms from <strong>GPT-6.3 Astra</strong>, <strong>Muse Wonder</strong>, and <strong>Gemini 4 Neon</strong>. After locking the author essay, the human author reviewed all four raw machine runs and picked <strong>Gemini 4 Neon</strong> (<em>Own the Liability, Not the Skill</em>, <a href="development/#machine-neon">read Neon&rsquo;s draft</a>) #1 and <strong>Claude Opus 5.6</strong> a close #2&mdash;noting a first for Signal &amp; Noise: preferring two machine-only drafts over the human/AI essay because staying inside an economic playbook made the central points land more cleanly and less diffusely (while crediting Opus 5.6 for the insight not to postpone friendship, marriage, children, and home until career security arrives).</li>
</ul></div>"""

RULING_BLOCK = f"""<div class="callout coral" id="ruling"><p>{html.escape(STATUS)}</p>
<ul>
<li>Author freeze <code>author-essay-FROZEN.md</code>, sha256 <code>{AUTHOR_HASH}</code>. Claude Opus 5.6 base + author edits (<code>can&rsquo;t</code> &rarr; <code>shouldn&rsquo;t</code>; Option A tense-aligned landing incorporating Muse Wonder&rsquo;s closing phrase &ldquo;a life that does not depend on outrunning the machine&rdquo;).</li>
<li>Machine freeze <code>machine-essay-FROZEN.md</code>, sha256 <code>{MACHINE_HASH}</code>. Synthesis anchored on Claude Opus 5.6 + targeted mechanisms from GPT-6.3 Astra, Muse Wonder, and Gemini 4 Neon, edited by an isolated Gemini subagent with zero access to the author&rsquo;s thesis, raw notes, or pre-drafting brainstorms.</li>
<li>Official Stage C critic: GPT-6.2 Sol (<code>openai/gpt-6.2-sol</code>, reasoning <code>low</code>). Gemini did not self-audit its own editorial work.</li>
<li>Ethical Floor: 0 blocking defects on either final freeze. All ARGUMENT and SCOPE objections live here rather than above the essays.</li>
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
        <a class="sn-masthead" href="https://www.signalandnoise.email/projects/">Playground</a>
      </div>
      <nav class="sn-nav" aria-label="Signal &amp; Noise"><a href="https://www.signalandnoise.email/about/">About</a> <a href="https://www.signalandnoise.email/subscribe/">Follow</a></nav>
    </div>
  </div>
</header>"""


def site_footer(depth: str = "", variant: str = "shell") -> str:
    return f"""<footer class="sn-site-foot sn-site-foot--{variant}" data-sn-footer="1">
  <div class="sn-foot-inner">
    <p class="sn-foot-note">Signal &amp; Noise is written under the pen name Synthia Cipher. Public audit trail and companion records.</p>
    <p class="sn-foot-links"><a href="https://www.signalandnoise.email/">Signal &amp; Noise</a> · <a href="https://www.signalandnoise.email/projects/">Playground</a> · <a href="https://www.signalandnoise.email/archive/">Archive</a> · <a href="https://www.signalandnoise.email/about/">About</a> · <a href="https://www.signalandnoise.email/subscribe/">Follow</a></p>
  </div>
</footer>"""


SRC_CSS = (
    ".src-legend{display:flex;flex-wrap:wrap;gap:.4rem 1.4rem;margin:0 0 1rem;padding:.7rem .9rem;border:1px solid rgba(0,0,0,.1);border-radius:8px;font-family:system-ui,sans-serif;font-size:.86rem}"
    ".src-legend p{margin:0}"
    ".src-key{display:inline-block;margin-right:.35rem;padding:.08rem .45rem;border-radius:3px;font-weight:700;font-size:.72rem;letter-spacing:.06em;text-transform:uppercase}"
    ".src-key-h{background:#fbe9d0;color:#7a1f1f;border-left:3px solid #7a1f1f}"
    ".src-key-g{background:#e6ecf3;color:#3d4a5c;border-left:3px solid #3d4a5c}"
    ".src-mix{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.65}"
    ".src-mix.src-rich{white-space:normal}"
    ".src-mix.src-rich h3{margin:1.1rem 0 .45rem;font-size:1.05rem}.src-mix.src-rich h3:first-child{margin-top:0}"
    ".src-mix.src-rich h4{margin:1rem 0 .35rem;font-size:.96rem}"
    ".src-mix.src-rich hr{border:0;border-top:1px solid rgba(0,0,0,.12);margin:1rem 0}"
    ".src-g{white-space:normal;overflow-wrap:anywhere;line-height:1.6;background:#f4f7fb;border-left:3px solid #3d4a5c;padding:.85rem 1rem;border-radius:0 6px 6px 0;margin:1rem 0}"
    ".src-g h3{margin:0 0 .5rem;font-size:1rem}.src-g ol{margin:.45rem 0 0 1.25rem;padding:0}.src-g li{margin:.35rem 0}"
)


def _render_inline_src(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", s)
    return s


def _render_source_md(md: str) -> str:
    raw_blocks = md.rstrip("\n").split("\n\n")
    out = []
    for b in raw_blocks:
        extra_gap = False
        if b.startswith("\n"):
            extra_gap = True
            b = b[1:]
        gap_attr = ' data-gap="1"' if extra_gap else ""
        if b == "---":
            out.append("<hr>")
        elif b.startswith("#### "):
            out.append(f"<h4{gap_attr}>{_render_inline_src(b[5:])}</h4>")
        elif b.startswith("### "):
            out.append(f"<h3{gap_attr}>{_render_inline_src(b[4:])}</h3>")
        else:
            lines = b.split("\n")
            list_idx = next((i for i, ln in enumerate(lines) if re.match(r"^\d+\.\s+", ln)), None)
            if list_idx is not None and all(re.match(r"^\d+\.\s+", ln) for ln in lines[list_idx:]):
                if list_idx > 0:
                    pre = "<br>\n".join(_render_inline_src(ln) for ln in lines[:list_idx])
                    out.append(f"<p{gap_attr}>{pre}</p>")
                items = "\n".join(
                    f"<li>{_render_inline_src(re.sub(r'^\\d+\\.\\s+', '', ln))}</li>"
                    for ln in lines[list_idx:]
                )
                out.append(f"<ol>{items}</ol>")
            else:
                inner = "<br>\n".join(_render_inline_src(ln) for ln in lines)
                out.append(f"<p{gap_attr}>{inner}</p>")
    return "\n".join(out)


def _roundtrip_source_md(html_str: str) -> str:
    tokens = re.findall(r'<(h3|h4|p)( data-gap="1")?>(.*?)</\1>|(<hr>)', html_str, re.S)
    blocks = []
    for tag, gap, inner, hr in tokens:
        if hr:
            blocks.append("---")
        else:
            txt = re.sub(r"<br>\n?", "\n", inner)
            txt = re.sub(r"<strong>(.*?)</strong>", r"**\1**", txt, flags=re.S)
            txt = re.sub(r"<em>(.*?)</em>", r"*\1*", txt, flags=re.S)
            txt = html.unescape(txt)
            prefix = "\n" if gap else ""
            if tag == "h3":
                blocks.append(f"{prefix}### {txt}")
            elif tag == "h4":
                blocks.append(f"{prefix}#### {txt}")
            else:
                blocks.append(f"{prefix}{txt}")
    return "\n\n".join(blocks) + "\n"


def source_material_html() -> str:
    text = read_src("essays/source-material-PUBLIC.md")
    ai_ref = read_src("essays/brainstorm-context-AI-SUMMARY.md")
    legend = (
        '<div class="src-legend" role="note" aria-label="Legend">'
        '<p><span class="src-key src-key-h">Author</span> Verbatim human thesis statement and author-written raw note excerpts from the pre-drafting brainstorm.</p>'
        '<p><span class="src-key src-key-g">AI summary</span> Brief context note summarizing three structural refinements the author adopted from the brainstorm (excluding unverified stats).</p></div>'
    )
    return (
        legend
        + f'<div class="src-mix src-rich">{_render_source_md(text)}</div>'
        + f'<p class="meta">{words(text)} words. Verbatim author turns, typos kept. '
        + f"sha256 of the author&rsquo;s raw notes <code>{SOURCE_MATERIAL_HASH}</code>.</p>"
        + '<p><span class="src-key src-key-g">AI summary</span> Added separately to the offline OpenRouter prompt:</p>'
        + f'<div class="src-g">{_render_source_md(ai_ref)}</div>'
    )


def provenance_aside(prefix: str) -> str:
    qs = "".join(f'<p class="provenance-question">{html.escape(q)}</p>' for q in QUESTIONS)
    return (
        '<aside class="provenance" aria-label="Origin of this machine essay">'
        '<p class="provenance-label">The question given to the AI:</p>'
        f"{qs}"
        "<p>This question, in the author&rsquo;s own words, is the sole human input. "
        "An isolated Gemini subagent (never shown the author&rsquo;s thesis, raw notes, or either pre-drafting brainstorm) designed an independent essay prompt, "
        f'ran four models in parallel (<a href="{prefix}development/#machine-question">Full prompt</a>; '
        f'<a href="{prefix}source/metadata/isolation.json">isolation record</a>), and synthesized Claude Opus 5.6 as the primary structural spine with targeted mechanisms from GPT-6.3 Astra, Muse Wonder, and Gemini 4 Neon.</p>'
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
  <meta name="description" content="Audit for Signal &amp; Noise Issue 43, {html.escape(AUTHOR_TITLE)}: ethical-floor check, GPT-6.2 Sol Stage C objections, cross-picks, and full machine-essay audit.">
  <title>Issue 43 Audit - {html.escape(AUTHOR_TITLE)}</title>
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 43 &middot; December 29, 2026 &middot; Synthia Cipher</p></div>
          <h1 class="page-title">{html.escape(AUTHOR_TITLE)}</h1>
          <p class="lede">Audit for Issue 43 (December 29, 2026). Companions: the <a href="{AUTHOR_WEB}">human/AI essay</a>, the <a href="{MACHINE_WEB}">machine essay</a>, and the <a href="{SOURCE_WEB}">author&rsquo;s raw notes</a>.</p>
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
            <div class="callout mint"><p><strong>Canonicality.</strong> Signal &amp; Noise stands behind Issue 43, <em>{html.escape(AUTHOR_TITLE)}</em>. The machine essay, <a href="{MACHINE_WEB}">{html.escape(MACHINE_TITLE)}</a>, is an independent companion (<a href="machine-version/">inspection copy</a>). Author freeze sha256 <code>{AUTHOR_HASH}</code> ({author_words} whitespace tokens in Markdown). Machine freeze sha256 <code>{MACHINE_HASH}</code> ({machine_words} whitespace tokens).</p></div>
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
            <h2 id="stage-c-author-sol">Official Stage C raw return &mdash; author essay, GPT-6.2 Sol (low)</h2>
            {leg_a}
          </section>
          <section class="content-section" id="credits">
            <h2>Credits and cost</h2>
            <p>Actual OpenRouter API-reported total <strong>${COST_TOTAL}</strong> across 10 paid calls (Stage C audits: ${AUDIT_COST}; 0 retries).</p>
            {credits}
            <p>Per-run ledger: <a href="source/metadata/costs.json">costs.json</a>. Isolation check: <a href="source/metadata/isolation.json">isolation.json</a>.</p>
          </section>
          <section class="content-section" id="source-material">
            <h2>Author&rsquo;s raw notes</h2>
            <p>The author&rsquo;s verbatim human thesis statement and raw note excerpts from the pre-drafting brainstorm, with a separately marked AI summary of three accepted structural refinements. Newsletter page: <a href="{SOURCE_WEB}">Author&rsquo;s raw notes &mdash; Issue 43</a>. Raw file: <a href="source/essays/source-material-PUBLIC.md">source-material-PUBLIC.md</a>.</p>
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
  <meta name="description" content="{html.escape(MACHINE_TITLE)}: the machine essay for Signal &amp; Noise Issue 43, inspection copy of machine-essay-FROZEN.md.">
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 43 &middot; December 29, 2026 &middot; The machine&rsquo;s version</p></div>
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
            <div class="callout"><p><strong>About this piece.</strong> This is the machine-only essay for Issue 43, anchored on Claude Opus 5.6 with targeted mechanisms from GPT-6.3 Astra, Muse Wonder, and Gemini 4 Neon, produced by an isolated AI editor subagent with zero access to the author&rsquo;s thesis, raw notes, or pre-drafting brainstorms. Findings live on <a href="audit/">its audit</a>. Newsletter page: <a href="{MACHINE_WEB}">{html.escape(MACHINE_TITLE)}</a>. Freeze sha256 <code>{MACHINE_HASH}</code>.</p></div>
            {body}
            <div class="callout mint"><p><strong>Cross-Pick.</strong> After the isolated AI editor locked <em>Rent Your Skills, Own Your Ground</em> (Claude Opus 5.6 spine + Astra, Wonder, and Neon mechanisms), the human author read all four raw machine runs and named <strong>Gemini 4 Neon</strong> (<em>Own the Liability, Not the Skill</em>, <a href="../development/#machine-neon">read it here</a>) #1 and <strong>Claude Opus 5.6</strong> a close #2&mdash;noting a first for Signal &amp; Noise: preferring two machine-only essays over the human/AI essay.</p></div>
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
  <meta name="description" content="Machine audit for Signal &amp; Noise Issue 43, {html.escape(MACHINE_TITLE)}: ethical-floor check, GPT-6.2 Sol Stage C objections, cross-picks, and audit trail.">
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 43 &middot; December 29, 2026 &middot; Machine&rsquo;s version</p></div>
          <h1 class="page-title">{html.escape(MACHINE_TITLE)}</h1>
          <p class="lede">Machine audit for Issue 43 (December 29, 2026). Companions: the <a href="{MACHINE_WEB}">machine essay</a> (<a href="../">inspection copy</a>), the <a href="{AUTHOR_WEB}">human/AI essay</a> (<a href="../../">its audit</a>), and the <a href="{SOURCE_WEB}">author&rsquo;s raw notes</a>.</p>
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
            <div class="callout mint"><p><strong>Canonicality.</strong> This page audits the machine essay for Issue 43, <em>{html.escape(MACHINE_TITLE)}</em> (<code>machine-essay-FROZEN.md</code>, sha256 <code>{MACHINE_HASH}</code>, {machine_words} whitespace tokens; synthesis anchored on Claude Opus 5.6 with mechanisms from GPT-6.3 Astra, Muse Wonder, and Gemini 4 Neon). Inspection copy: <a href="../">here</a>. Author audit: <a href="../../">here</a>. Development record: <a href="../../development/">the conversation behind this</a>.</p></div>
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
            <h2 id="stage-c-machine-sol">Official Stage C raw return &mdash; machine essay, GPT-6.2 Sol (low)</h2>
            {leg_a}
          </section>
          <section class="content-section" id="credits">
            <h2>Credits and cost</h2>
            <p>Actual OpenRouter API-reported total <strong>${COST_TOTAL}</strong> across 10 paid calls (Stage C audits: ${AUDIT_COST}; 0 retries).</p>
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
    "model_note": "Let's update our 4-models to Opus 5.6 (high) (replacing Fable), GPT-6.3 Astra (high), and Neon and Wonder unchanged.",
    "selection": "My pick (based intuition more than anything else) is Opus draft with the following tweaks if nothing breaks.",
    "lock_it": "Option A and Lock it!",
    "machine_crosspick": 'For the first time since Signal & Noise was started, I\'ve experienced "The Bitter Lesson" for writing!',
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
    parts.append('<div class="day">December 25&ndash;29, 2026 · times PT</div>')
    parts.append(_step(
        "Before starting Issue 43 drafting, the author held two conversations with Gemini (web app, Gemini 4 Neon / Deeper analysis): first developing the three-tier career and life framework over 18 turns (Dec 25&ndash;29), and second refining the standalone originating question for the Machine Essay (4 turns, Dec 29). Both conversations are archived verbatim below."
        + _artifact("Pre-drafting brainstorm conversation 1: Human Value in the Age of AI (18 turns, verbatim)", pre_transcript_html("development/conv1-brainstorm.md"), "conv1-brainstorm")
        + _artifact("Pre-drafting brainstorm conversation 2: Originating Question Refinement (4 turns, verbatim)", pre_transcript_html("development/conv2-question-refinement.md"), "question-brainstorm"),
        block=True,
    ))
    parts.append(_human(
        "issue request, thesis & originating question · Dec 29, 11:45 AM",
        "<p><strong>Human thesis statement:</strong> Because AI and robotics will eventually erode almost every skill moat (and compress headcount even in protected professions) young people should avoid chasing &ldquo;AI-proof careers&rdquo; and instead treat regulated, low-debt fields as a temporary harvesting window to accumulate ownership, extend their runway through system auditing and institutional trust, and simultaneously build the permanent human capacities (constraint-driven craft, normative value judgment, and civic-relational standing) whose worth outlives wages.</p>"
        "<p><strong>Machine essay question:</strong></p><blockquote>" + _esc_quote(DECISION_QUOTES["request_q"]) + "</blockquote>"
        + _artifact("Author's raw notes (verbatim excerpts from brainstorm) + separate AI summary",
                    '<div id="source-material"></div>' + source_material_html())
        + _artifact("Editorial prompt (verbatim)", P("development/editorial-prompt.md"), "editorial-prompt")
        + _artifact("Machine-only question (verbatim)", P("development/machine-question-VERBATIM.md")),
        anchor="request",
    ))
    parts.append(_human("model slate update · Dec 29, 11:53 AM", _esc_quote(DECISION_QUOTES["model_note"])))
    parts.append(_step(
        f'Launched four isolated Author-assist OpenRouter runs from the identical <a href="{src("development/submitted-prompt.md")}">submitted prompt</a> ($0.544970 total, 0 retries, 0 em dashes across all four). '
        "In parallel, a completely isolated Machine Essay subagent (zero exposure to the author&rsquo;s thesis, raw notes, or either pre-drafting brainstorm) designed the machine essay prompt and ran the same four models ($0.655171 across 4 clean first-attempt calls, 0 retries).",
        block=True, anchor="submitted-prompt",
    ))
    author_drafts = [
        ("author-opus", "Claude Opus 5.6 · reasoning high", "“There Is No AI-Proof Career. Take the License Anyway.” · 1,008 body words · 0 em dashes · $0.117280 · selected as base by author", "development/author-alternatives/01-claude-opus-5.6.md"),
        ("author-astra", "GPT-6.3 Astra · reasoning high", "“Your Profession Can Survive AI Without You” · 1,086 body words · 0 em dashes · $0.162764 · AI editorial partner's cross-pick", "development/author-alternatives/02-gpt-6.3-astra.md"),
        ("author-neon", "Gemini 4 Neon · reasoning high", "“Stop Chasing \"AI-Proof Careers.\" Harvest the Window Instead.” · 1,003 body words · 0 em dashes · $0.106182", "development/author-alternatives/03-gemini-4-neon.md"),
        ("author-muse", "Muse Wonder · reasoning max", "“Stop Chasing an AI-Proof Job” · 945 body words · 0 em dashes · $0.158744 · closing phrase contributor", "development/author-alternatives/04-muse-wonder.md"),
    ]
    for anchor, who, meta, rel in author_drafts:
        parts.append(_ai(who + " · author-assist draft",
                         f'<p class="meta-line">{html.escape(meta)}</p>' + _artifact("Full output as returned", P(rel), anchor)))
    parts.append(_ai(EDITOR + " · initial recommendation",
                     "<p>Recorded GPT-6.3 Astra (<em>Your Profession Can Survive AI Without You</em>) as #1 single-draft cross-pick before author selection, narrowly ahead of Claude Opus 5.6.</p>"
                     + _artifact("Author comparison notes", P("development/author-comparison.md"), "author-comparison")))
    parts.append(_step(
        "Isolated Machine Essay subagent ran four isolated models on the originating question alone and sealed its verdict until the author essay locked "
        f'(<a href="{src("metadata/isolation.json")}">isolation record</a>).'
        + _artifact("Full machine prompt as sent", P("development/machine-question.md"), "machine-question"),
        block=True, anchor="alternatives",
    ))
    machine_drafts = [
        ("machine-opus", "Claude Opus 5.6 · reasoning high", "“Rent Your Skills, Own Your Ground” · 1,098 body words · 0 em dashes · $0.049332 · primary structural spine & author's close #2", "development/machine-alternatives/01-claude-opus-5.6.md"),
        ("machine-astra", "GPT-6.3 Astra · reasoning high", "“Build a Career Around a Problem You Can Follow” · 979 body words · 0 em dashes · $0.103448 · synthesis contributor", "development/machine-alternatives/02-gpt-6.3-astra.md"),
        ("machine-neon", "Gemini 4 Neon · reasoning high", "“Own the Liability, Not the Skill” · 1,053 body words · 0 em dashes · $0.321879 · synthesis contributor & human author's #1 cross-pick", "development/machine-alternatives/03-gemini-4-neon.md"),
        ("machine-muse", "Muse Wonder · reasoning max", "“Own the Consequence, Rent the Skill” · 1,053 body words · 0 em dashes · $0.180512 · synthesis contributor", "development/machine-alternatives/04-muse-wonder.md"),
    ]
    for anchor, who, meta, rel in machine_drafts:
        parts.append(_ai(who + " · machine-only essay",
                         f'<p class="meta-line">{html.escape(meta)}</p>' + _artifact("Full essay as returned", P(rel), anchor)))
    parts.append(_ai("Isolated Machine Essay Editor (Gemini subagent) · synthesis & selection",
                     "<p>Anchored on Claude Opus 5.6 (<em>Rent Your Skills, Own Your Ground</em>) as structural and stylistic spine, selectively incorporating mechanisms from GPT-6.3 Astra, Muse Wonder, and Gemini 4 Neon (1,116 body words, 0 em dashes).</p>"
                     + _artifact("Isolated machine comparison", P("development/machine-comparison.md"), "machine-comparison")))
    parts.append(_human(
        "base selection & tweaks · Dec 29, 6:37 PM",
        "<p>OK, Excellent. My pick (based intuition more than anything else) is Opus draft with the following tweaks if nothing breaks. Let me know what you think:</p>"
        "<p>Tweak &ldquo;They still can&rsquo;t be postponed until the paychecks stop, because trust and judgment take years to build.&rdquo; to &ldquo;They still shouldn&rsquo;t be postponed until the paychecks stop, because trust and judgment take years to build.&rdquo;</p>"
        "<p>And change landing to &ldquo;If she sees the window for what it is, she can build a life that does not depend on outrunning the machine.&rdquo;</p>",
        anchor="selection",
    ))
    parts.append(_ai(EDITOR + " · Rev 1 (Option A vs. Option B tense alignment)",
                     "<p>Confirmed <code>can&rsquo;t</code> &rarr; <code>shouldn&rsquo;t</code>; flagged the verb-tense shift in Opus&rsquo;s original final paragraph and presented Option A (recasting the first two sentences of the closing paragraph to present/future tense so the author&rsquo;s exact closing line lands verbatim, 988 body words, 0 em dashes) vs. Option B (keeping Opus&rsquo;s three callbacks + closing punchline, 1,021 body words). Noted attribution to Muse Wonder for the closing phrase.</p>"
                     + _artifact("Revision 1 (Option A)", P("development/revision-history/rev-01.md"), "revisions")))
    parts.append(_human("lock · Dec 29, 6:57 PM", _esc_quote(DECISION_QUOTES["lock_it"]), anchor="approval"))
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
    parts.append(_human(
        "machine cross-pick & \"Bitter Lesson\" reaction · Dec 29, 9:05 PM",
        "<p>Wow. OK, this is fascinating! For the first time since Signal &amp; Noise was started, I&rsquo;ve experienced &ldquo;The Bitter Lesson&rdquo; for writing! (And it&rsquo;s not really bitter imo since if it holds, it just means the human value in writing is moving from &ldquo;creating/guiding content&rdquo; to &ldquo;asking the right questions&rdquo;.). This is a first! I like two of the machine only essays better than my human/AI essay, with Gemini&rsquo;s being #1 because it makes the &ldquo;Own the Liability, Not the Skill&rdquo; case the most cleanly/clearly and with Opus a close second. Opus also should get credit for this insight that I think the other models (and I) missed: &ldquo;The same reasoning should govern life outside work. The old bargain told the young to postpone: friendship, marriage, children, and home could wait until the career was secure. If security of that kind is no longer on offer, the waiting has no end date. Build these things early and alongside the work. Live near people who would lend you a car. Marry, if you wish to, someone who treats a setback as a shared problem. These bonds are goods in themselves, and they are also what lets a person begin again at forty without falling apart.&rdquo; And while I still think permanent worth in mortal limits outside wages are important, I think the machine essays move to stay inside an economic playbook makes the machine essay(s) land better/makes the central points better &amp; less diffuse (than my essay).</p>",
        anchor="cross-pick-turn",
    ))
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
  <meta name="description" content="Extended Development Record for Signal &amp; Noise Issue 43, {html.escape(AUTHOR_TITLE)}: both pre-drafting brainstorm transcripts, verbatim author turns, all eight isolated model drafts, cross-picks, and Stage C audit.">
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
          <div class="issue-eyebrow"><p class="eyebrow">Issue 43 &middot; December 29, 2026 &middot; Extended Development Record</p></div>
          <h1 class="page-title">Extended Development Record &mdash; {html.escape(AUTHOR_TITLE)}</h1>
          <p class="lede">Issue 43, December 29, 2026. The conversation behind both essays, start to finish: both pre-drafting Gemini brainstorm transcripts, verbatim author turns, all eight isolated model drafts, cross-picks (including the author&rsquo;s first &ldquo;Bitter Lesson&rdquo; moment), and the independent GPT-6.2 Sol (low) audit.</p>
          {nav_top("development")}
        </div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="shell reading-layout">
        <article class="reading-content issue-record-content">
          <section class="content-section" id="overview">
            <div class="frame"><span class="frame-name">Read first &mdash; what this record is</span>
              <p>Issue 43 pairs a Claude Opus 5.6 base essay (with author tweaks and a closing phrase from Muse Wonder) against an independent machine essay (<em>Rent Your Skills, Own Your Ground</em>) anchored on Claude Opus 5.6 with mechanisms from GPT-6.3 Astra, Muse Wonder, and Gemini 4 Neon, produced by an isolated Gemini subagent that never saw the author&rsquo;s thesis, raw notes, or pre-drafting brainstorms. Official Stage C critic: GPT-6.2 Sol (<code>low</code>).</p>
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
            <p class="meta">Every public file for Issue 43.</p>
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


INDEX_ROW = """          <article class="issue-row" data-issue-row data-status="complete" data-search="43 issue 43 there is no ai-proof career take the license anyway rent your skills own your ground ai robotics skill moat headcount compression time-horizon arbitrage ownership bitter lesson claude opus 5.6 cross-picks raw notes source material machine companion machine-version issue-043-source-material">
            <div class="issue-index">43</div>
            <div class="issue-copy"><a href="https://scipher888.github.io/signal-noise-audit-snapshot/issues/issue-043/">There Is No AI-Proof Career. Take the License Anyway.</a></div>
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
    if "issues/issue-043/" not in text:
        needle = '          <article class="issue-row" data-issue-row data-status="complete" data-search="42 issue 42'
        if needle not in text:
            raise SystemExit("issues index anchor for issue 42 not found")
        text = text.replace(needle, INDEX_ROW + needle, 1)
    else:
        text = re.sub(
            r'          <article class="issue-row" data-issue-row data-status="complete" data-search="43 issue 43.*?</article>\n',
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
    for q in QUESTIONS:
        if f'<p class="provenance-question">{html.escape(q)}</p>' not in machine:
            raise SystemExit("machine question not verbatim on inspection page")
    if machine.index("</aside>") > machine.index("For most of the last century, a career worked like a well."):
        raise SystemExit("provenance aside must precede the essay")
    essay = read_src("essays/machine-essay-FROZEN.md")
    machine_plain = html.unescape(re.sub(r"<[^>]+>", "", machine))
    for para in [p.strip() for p in essay.split("\n\n")]:
        if para.startswith("#") or para.startswith("*") or para.startswith(">"):
            continue
        plain_para = _strip_md_for_match(para)
        if plain_para not in machine_plain:
            raise SystemExit(f"machine essay paragraph missing from inspection page: {plain_para[:60]}")
    author_essay = read_src("essays/author-essay-FROZEN.md")
    dev_plain = html.unescape(re.sub(r"<[^>]+>", "", dev))
    for para in [p.strip() for p in author_essay.split("\n\n") if p.strip() and not p.startswith("#") and not p.startswith("*") and not p.startswith(">")]:
        plain = _strip_md_for_match(para)
        if plain not in dev_plain:
            raise SystemExit(f"author freeze paragraph missing from development record: {plain[:60]}")
    mix = re.search(r'<div class="src-mix src-rich">(.*?)</div>', dev.split('id="source-material"', 1)[1], re.S).group(1)
    if _roundtrip_source_md(mix) != read_src("essays/source-material-PUBLIC.md"):
        raise SystemExit("source material on development page is not verbatim")
    for anchor in ["conv1-brainstorm", "question-brainstorm", "author-opus", "author-astra", "author-neon", "author-muse", "machine-opus", "machine-astra", "machine-neon", "machine-muse", "machine-question", "revisions", "source-material", "alternatives", "decision", "freeze"]:
        if f'id="{anchor}"' not in dev:
            raise SystemExit(f"missing development section {anchor}")
    if "Cross-Picks" not in author or "Cross-Picks" not in maudit:
        raise SystemExit("cross-picks missing from audit pages")
    if "labeled by model" in dev.lower():
        raise SystemExit("forbidden 'labeled by model' chrome wording in development page")
    for pname, pblob in blobs.items():
        if f'assets/styles.css?v={CSS_V}' not in pblob or '<body class="issue-record">' not in pblob or 'sn-site-foot--shell' not in pblob:
            raise SystemExit(f"{pname} does not match the unified .issue-record design system")
    for pname, pblob in blobs.items():
        pdir = (ROOT / pname).parent
        for href in re.findall(r'href="([^"]+)"', pblob):
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = (pdir / href.split("#", 1)[0].split("?", 1)[0]).resolve()
            if not target.exists():
                raise SystemExit(f"broken relative href {href} in {pname} -> {target}")
    if not index_lists_issue(index, 43):
        raise SystemExit("issues/index.html does not cleanly list issue 43 with synced count")
    expected = {
        "index.html": author_page(),
        "machine-version/index.html": machine_essay_page(),
        "machine-version/audit/index.html": machine_audit_page(),
        "development/index.html": development_page(),
    }
    for p, exp in expected.items():
        if blobs[p] != exp:
            raise SystemExit(f"{p} is out of date; re-run build.py")
    print(f"OK: issue-043 check passed (4 pages, {len(scan_targets)} files scanned, 0 leaks, hashes & links verified)")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check_pages()
    else:
        write_pages()
        check_pages()
