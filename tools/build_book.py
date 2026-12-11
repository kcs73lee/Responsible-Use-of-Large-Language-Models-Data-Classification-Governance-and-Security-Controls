## Build a bookdown-style static HTML book from docs/*.md. Standard library only.
## Usage: python tools/build_book.py            build into book/
##        python tools/build_book.py --check    build, then verify links, anchors, dashes, structure
## Open book/index.html in any browser. Everything uses relative paths, so it works from a local folder.
import hashlib
import html
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT = ROOT / "book"
ASSETS = ROOT / "tools" / "assets"
EM_DASH = chr(0x2014)  ## built from its code so this file never contains the character itself
BOOK_TITLE = "Responsible Use of Large Language Models (LLM)"
BOOK_SUBTITLE = "A guide to data security and governance"

## One-line description of each chapter, shown on the title page. Keyed by the file name without its number.
BLURBS = {
    "introduction": "Why responsible use matters, what happens to your data, and five rules that cover most of the risk.",
    "classify_your_data": "Four data levels, a quick decision test and how to send less.",
    "governance": "Roles, seven policy rules, a vendor checklist and the records to keep.",
    "security_controls": "Layered defense, a gateway pattern, prompt injection and incident response.",
    "examples": "Avoid, good and better ways to handle common tasks, three scenarios and practice questions.",
    "limitations": "What this guide does not cover and where the controls can fail.",
    "reference_sheets": "The key points on one page each, for users, managers, leads and developers.",
    "further_reading": "Standards and frameworks to read next.",
}


## One section of a chapter (a heading and its text), used for the sidebar and the search index.
@dataclass
class Section:
    level: int
    number: str
    title: str
    anchor: str
    text: list = field(default_factory=list)


## One chapter: its source file, output file, title, number, rendered body and sections.
@dataclass
class Chapter:
    num: int
    stem: str
    slug: str
    title: str
    body: str = ""
    sections: list = field(default_factory=list)


## Turn a heading into a url-safe anchor, adding -2, -3 if the same anchor was already used on the page.
def slugify(text: str, used: set) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
    anchor, n = base, 2
    while anchor in used:
        anchor, n = f"{base}-{n}", n + 1
    used.add(anchor)
    return anchor


## The short form of a chapter title for the sidebar and pager: the part before the first colon.
def short_title(title: str) -> str:
    return title.split(":")[0].strip()


## Make a chapter page file name such as 01-introduction.html.
def page_name(num: int, stem: str) -> str:
    return f"{num:02d}-{stem.replace('_', '-')}.html"


## Convert inline markdown (code, links, bold, italic) to html. `rich` adds chapter links and level badges.
def inline(text: str, rich: bool = True, pages: dict | None = None) -> str:
    text = html.escape(text, quote=False)
    codes: list[str] = []

    ## Pull code spans out first so nothing inside them is touched.
    def stash(m):
        codes.append(f"<code>{m.group(1)}</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    if rich:
        if pages:
            text = re.sub(r"(?i)\bchapter (\d+)\b",
                          lambda m: f'<a href="{pages[int(m.group(1))]}">{m.group(0)}</a>' if int(m.group(1)) in pages else m.group(0),
                          text)
        text = re.sub(r"\b(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED)\b",
                      lambda m: f'<span class="lvl lvl-{m.group(1).lower()}">{m.group(1)}</span>', text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


## Remove tags and collapse spaces, for the search index.
def plain(markup: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


## Split a markdown table row into cell strings.
def split_row(line: str) -> list:
    return [c.strip() for c in line.strip().strip("|").split("|")]


## Render one chapter's markdown into html and collect its sections.
def render(md: str, num: int, pages: dict):
    lines = md.split("\n")
    out: list[str] = []
    sections: list[Section] = []
    used: set = set()
    counters = [0, 0]
    title = ""
    cur: Section | None = None
    i = 0

    ## Add finished html to the output and to the current section's search text.
    def emit(markup: str):
        out.append(markup)
        if cur is not None:
            cur.text.append(plain(markup))

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        ## fenced code block
        if line.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            emit(f"<pre><code>{html.escape(chr(10).join(buf))}</code></pre>")
            continue
        ## headings
        m = re.match(r"^(#{1,3}) (.+)$", line)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                title = text
                cur = Section(1, str(num), text, slugify(text, used))
                sections.append(cur)
                out.append(f'<h1 id="{cur.anchor}"><span class="secnum">{num}</span> {inline(text, False)}</h1>')
            else:
                if level == 2:
                    counters = [counters[0] + 1, 0]
                    number = f"{num}.{counters[0]}"
                else:
                    counters[1] += 1
                    number = f"{num}.{counters[0]}.{counters[1]}"
                cur = Section(level, number, text, slugify(text, used))
                sections.append(cur)
                out.append(f'<h{level} id="{cur.anchor}"><span class="secnum">{number}</span> {inline(text, False)}'
                           f'<a class="anchor" href="#{cur.anchor}" aria-label="Link to section: {html.escape(text, quote=True)}">#</a></h{level}>')
            i += 1
            continue
        ## horizontal rule
        if re.match(r"^---+$", line.strip()):
            emit("<hr>")
            i += 1
            continue
        ## table
        if line.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            head, body = split_row(rows[0]), [split_row(r) for r in rows[2:]]
            label = html.escape("Table with columns: " + ", ".join(head), quote=True)
            t = [f'<div class="table-wrap" tabindex="0" role="group" aria-label="{label}"><table><thead><tr>']
            t += [f'<th scope="col">{inline(c, True, pages)}</th>' for c in head]
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join(f"<td>{inline(c, True, pages)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            emit("".join(t))
            continue
        ## blockquote becomes a callout
        if line.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip())
                i += 1
            emit(f'<div class="callout">{inline(" ".join(buf), True, pages)}</div>')
            continue
        ## lists (one level)
        if re.match(r"^(- |\* |\d+\. )", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            items = []
            while i < len(lines) and re.match(r"^(- |\* |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\* |\d+\. )", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            has_boxes = any(re.match(r"^\[( |x)\] ", it) for it in items)
            parts = []
            for it in items:
                cb = re.match(r"^\[( |x)\] (.*)$", it)
                if cb:
                    done = " done" if cb.group(1) == "x" else ""
                    parts.append(f'<li class="check"><span class="box{done}" aria-hidden="true"></span><span>{inline(cb.group(2), True, pages)}</span></li>')
                else:
                    parts.append(f"<li>{inline(it, True, pages)}</li>")
            cls = ' class="checklist"' if has_boxes else ""
            emit(f"<{tag}{cls}>" + "".join(parts) + f"</{tag}>")
            continue
        ## paragraph
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3} |```|\||>|- |\* |\d+\. |---+$)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        emit(f"<p>{inline(' '.join(buf), True, pages)}</p>")
    return title, "\n".join(out), sections


## Read every chapter file and return Chapter objects (not yet rendered).
def load_chapters() -> list:
    chapters = []
    for p in sorted(DOCS.glob("[0-9][0-9]_*.md")):
        num = int(p.name[:2])
        stem = p.stem[3:]
        chapters.append(Chapter(num, stem, page_name(num, stem), ""))
    return chapters


## Build the left sidebar: all chapters, with the open chapter's sections listed under it.
def sidebar(chapters: list, current: Chapter | None, prefix: str = "") -> str:
    out = ['<ul class="toc">']
    out.append(f'<li class="{"active" if current is None else ""}"><a href="{prefix}index.html"{" aria-current=" + chr(34) + "page" + chr(34) if current is None else ""}>Title page</a></li>')
    for c in chapters:
        is_cur = current is not None and c.num == current.num
        out.append(f'<li class="chapter{" active" if is_cur else ""}"><a href="{c.slug}"{" aria-current=" + chr(34) + "page" + chr(34) if is_cur else ""}><b>{c.num}</b> {html.escape(short_title(c.title))}</a>')
        if is_cur:
            subs = [s for s in c.sections if s.level >= 2]
            out.append("<ul>" + "".join(
                f'<li class="lvl{s.level}"><a href="#{s.anchor}"><span class="secnum">{s.number}</span> {html.escape(s.title)}</a></li>'
                for s in subs) + "</ul>")
        out.append("</li>")
    out.append("</ul>")
    return "\n".join(out)


## Runs in <head> before the page paints: picks the theme and text size from the link (?theme=dark&fs=1.1),
## then storage, then window.name, then the system setting, so every page opens the way the reader left it.
HEAD_SCRIPT = """(function(){var r=document.documentElement,p={};
try{var q=new URLSearchParams(location.search);if(q.get('theme'))p.theme=q.get('theme');if(q.get('fs'))p.scale=parseFloat(q.get('fs'));}catch(e){}
if(!p.theme&&!p.scale){try{p=JSON.parse(localStorage.getItem('book-prefs')||'{}');}catch(e){}}
if(!p.theme&&!p.scale){var m=/book-prefs=([^;]*)/.exec(window.name);if(m){try{p=JSON.parse(m[1]);}catch(e){}}}
if(p.theme!=='dark'&&p.theme!=='light')delete p.theme;if(!(p.scale>=0.8&&p.scale<=1.6))delete p.scale;
window.__bookPrefs=p;
var t=p.theme||(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
r.setAttribute('data-theme',t);if(p.scale)r.style.setProperty('--scale',p.scale);})();"""


## Wrap a page body in the common layout (skip link, top bar, sidebar, main, footer).
def page(title: str, body: str, side: str, prev_next: str, version: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{html.escape(title)} | {BOOK_TITLE}</title>
<link rel="stylesheet" href="assets/style.css?v={version}">
<script>{HEAD_SCRIPT}</script>
</head>
<body>
<a class="skip" href="#content">Skip to main content</a>
<header class="topbar">
  <button id="toggle-side" type="button" aria-controls="sidebar" aria-expanded="true" aria-label="Contents"><span aria-hidden="true">&#9776;</span></button>
  <a class="brand" href="index.html">{BOOK_TITLE}</a>
  <div class="searchbox" role="search">
    <input id="search" type="search" placeholder="Search the guide" aria-label="Search the guide" autocomplete="off">
    <div id="results" class="results" hidden></div>
    <div id="search-status" class="sr-only" role="status" aria-live="polite"></div>
  </div>
  <span class="tools">
    <button id="font-down" type="button" aria-label="A-, smaller text" title="Smaller text">A-</button>
    <button id="font-up" type="button" aria-label="A+, larger text" title="Larger text">A+</button>
    <button id="theme" type="button" aria-pressed="false" aria-label="Dark mode" title="Dark mode"><span aria-hidden="true">&#9680;</span></button>
  </span>
</header>
<div class="layout">
<nav class="sidebar" id="sidebar" aria-label="Contents">
{side}
</nav>
<main class="content" id="content" tabindex="-1">
<article>
{body}
</article>
{prev_next}
</main>
</div>
<footer class="foot">General guidance only. For more resources on using LLMs (AI) responsibly, see the <a href="https://www.nist.gov/itl/ai-risk-management-framework" rel="noopener">NIST AI Risk Management Framework</a> and the <a href="https://genai.owasp.org/llm-top-10/" rel="noopener">OWASP Top 10 for LLM Applications</a>.</footer>
<script src="assets/search_index.js?v={version}"></script>
<script src="assets/book.js?v={version}"></script>
</body>
</html>
"""


## Make the previous and next links for a chapter.
def prev_next(chapters: list, idx: int) -> str:
    left = f'<a class="prev" href="{chapters[idx - 1].slug}">&larr; {html.escape(short_title(chapters[idx - 1].title))}</a>' if idx > 0 else '<a class="prev" href="index.html">&larr; Title page</a>'
    right = f'<a class="next" href="{chapters[idx + 1].slug}">{html.escape(short_title(chapters[idx + 1].title))} &rarr;</a>' if idx < len(chapters) - 1 else ""
    return f'<nav class="pager" aria-label="Chapter navigation">{left}{right}</nav>'


## Build the whole book into OUT and return the chapters.
def build() -> list:
    chapters = load_chapters()
    pages = {c.num: c.slug for c in chapters}
    for c in chapters:
        md = (DOCS / f"{c.num:02d}_{c.stem}.md").read_text(encoding="utf-8")
        c.title, c.body, c.sections = render(md, c.num, pages)
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in ASSETS.iterdir():
        shutil.copy(f, OUT / "assets" / f.name)
    version = hashlib.sha1(b"".join(f.read_bytes() for f in sorted(ASSETS.iterdir())) + b"".join(
        (DOCS / f"{c.num:02d}_{c.stem}.md").read_bytes() for c in chapters)).hexdigest()[:8]
    for idx, c in enumerate(chapters):
        (OUT / c.slug).write_text(page(c.title, c.body, sidebar(chapters, c), prev_next(chapters, idx), version), encoding="utf-8")
    ## title page
    toc = "".join(
        f'<li><a href="{c.slug}"><span class="n">{c.num}</span><span><b>{html.escape(c.title)}</b>'
        f'<small>{html.escape(BLURBS.get(c.stem, ""))}</small></span></a></li>' for c in chapters)
    title_body = f"""<section class="titlepage">
<p class="kicker">For people new to LLMs, and for the users, managers, security leads and developers who work with them</p>
<h1 class="booktitle">{BOOK_TITLE}</h1>
<p class="subtitle">{BOOK_SUBTITLE}</p>
<p><a class="button" href="{chapters[0].slug}">Start reading</a></p>
<ol class="bigtoc">{toc}</ol>
</section>"""
    (OUT / "index.html").write_text(
        page("Title page", title_body, sidebar(chapters, None),
             f'<nav class="pager" aria-label="Chapter navigation"><span></span><a class="next" href="{chapters[0].slug}">{html.escape(short_title(chapters[0].title))} &rarr;</a></nav>', version),
        encoding="utf-8")
    ## search index
    docs = []
    for c in chapters:
        for s in c.sections:
            docs.append({"t": f"{s.number} {s.title}", "c": f"{c.num}. {c.title}", "u": f"{c.slug}#{s.anchor}", "x": " ".join(s.text)})
    (OUT / "assets" / "search_index.js").write_text("// ## Generated by tools/build_book.py. Do not edit.\nwindow.SEARCH_INDEX = " + json.dumps(docs, ensure_ascii=False) + ";\n", encoding="utf-8")
    return chapters


## Verify the built book. Returns (problems, stats).
def check(chapters: list):
    problems = []
    files = {p.name for p in OUT.glob("*.html")}
    words = 0
    for p in sorted(list(OUT.glob("*.html")) + list(DOCS.glob("*.md"))):
        text = p.read_text(encoding="utf-8")
        if EM_DASH in text:
            problems.append(f"{p.name}: em dash")
    for p in sorted(OUT.glob("*.html")):
        text = p.read_text(encoding="utf-8")
        ids = re.findall(r'\bid="([^"]+)"', text)
        for dup in {i for i in ids if ids.count(i) > 1}:
            problems.append(f"{p.name}: duplicate id {dup}")
        for href in re.findall(r'href="([^"]+)"', text):
            if href.startswith(("http", "mailto:")):
                continue
            target, _, frag = href.partition("#")
            target = target.split("?")[0]
            tfile = target or p.name
            if tfile not in files and not (OUT / tfile).exists():
                problems.append(f"{p.name}: broken link {href}")
            elif frag and tfile.endswith(".html"):
                if f'id="{frag}"' not in (OUT / tfile).read_text(encoding="utf-8"):
                    problems.append(f"{p.name}: missing anchor {href}")
        for tag in ("table", "ul", "ol", "div", "section", "article", "main", "nav", "pre"):
            if len(re.findall(rf"<{tag}[\s>]", text)) != len(re.findall(rf"</{tag}>", text)):
                problems.append(f"{p.name}: unbalanced <{tag}>")
    for c in chapters:
        if not c.title:
            problems.append(f"{c.slug}: no H1")
        words += len(plain(c.body).split())
    cp, cn = check_contrast()
    problems += cp + check_structure()
    secs = sum(1 for c in chapters for s in c.sections if s.level == 2)
    return problems, {"chapters": len(chapters), "sections": secs, "words": words, "minutes": round(words / 200), "contrast_pairs": cn}


## Relative luminance and contrast ratio of two #rrggbb colors (WCAG 2 definition).
def contrast(fg: str, bg: str) -> float:
    ## Relative luminance of one #rrggbb color.
    def lum(h):
        h = h.lstrip("#")
        r, g, b = [int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)]
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
    hi, lo = sorted((lum(fg), lum(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


## Read the --name: value pairs from the first CSS rule whose selector matches.
def css_vars(css: str, selector: str) -> dict:
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", css)
    return dict(re.findall(r"(--[\w-]+)\s*:\s*(#[0-9a-fA-F]{6})", m.group(1))) if m else {}


## Check text and component contrast for both themes against WCAG AA (4.5:1 text, 3:1 interface parts).
def check_contrast():
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    problems, n = [], 0
    for theme, root_sel, tag_sel in (("light", ":root", ".lvl-{}"), ("dark", ':root[data-theme="dark"]', ':root[data-theme="dark"] .lvl-{}')):
        v = css_vars(css, ":root") if theme == "light" else {**css_vars(css, ":root"), **css_vars(css, root_sel)}
        pairs = [("text", "--fg", "--bg", 4.5), ("text on side", "--fg", "--side", 4.5), ("text on stripe", "--fg", "--stripe", 4.5),
                 ("muted text", "--muted", "--bg", 4.5), ("muted on side", "--muted", "--side", 4.5), ("muted on stripe", "--muted", "--stripe", 4.5),
                 ("muted on code", "--muted", "--code-bg", 4.5), ("link", "--accent", "--bg", 4.5), ("link on side", "--accent", "--side", 4.5),
                 ("link on stripe", "--accent", "--stripe", 4.5), ("link on hover tint", "--accent", "--accent-bg", 4.5),
                 ("text on hover tint", "--fg", "--accent-bg", 4.5), ("muted on hover tint", "--muted", "--accent-bg", 4.5),
                 ("button text", "--on-accent", "--accent-fill", 4.5), ("button edge vs page", "--accent-fill", "--bg", 3.0),
                 ("code text", "--fg", "--code-bg", 4.5), ("callout text", "--fg", "--callout", 4.5),
                 ("top bar text", "--topfg", "--top", 4.5), ("search text", "--topfg", "--top-field", 4.5),
                 ("search placeholder", "--top-placeholder", "--top-field", 4.5), ("search border vs top bar", "--top-border", "--top", 3.0),
                 ("search field vs top bar", "--top-field", "--top", 1.0), ("focus ring vs page", "--focus", "--bg", 3.0),
                 ("focus ring vs side", "--focus", "--side", 3.0), ("focus ring on top bar", "--topfg", "--top", 3.0),
                 ("checkbox mark vs page", "--muted", "--bg", 3.0),
                 ("nav button text", "--nav", "--bg", 4.5), ("nav button on hover", "--nav", "--nav-bg", 4.5),
                 ("nav button edge vs page", "--nav", "--bg", 3.0)]
        for name, f, b, need in pairs:
            n += 1
            if f not in v or b not in v:
                problems.append(f"contrast ({theme}): missing {f} or {b}")
                continue
            r = contrast(v[f], v[b])
            if r < need:
                problems.append(f"contrast ({theme}) {name}: {r:.2f}:1, needs {need}:1")
        ## Level tags: text on its own tint, or (outline-only tags) on every page surface.
        for lvl in ("public", "internal", "confidential", "restricted"):
            t = css_vars(css, tag_sel.format(lvl))
            surfaces = [t["--lb"]] if "--lb" in t else [v[k] for k in ("--bg", "--side", "--stripe")]
            for surface in surfaces:
                n += 1
                r = contrast(t["--lt"], surface)
                if r < 4.5:
                    problems.append(f"contrast ({theme}) level tag {lvl}: {r:.2f}:1, needs 4.5:1")
    return problems, n


## Collects the facts the structure check needs from one page.
class Facts(HTMLParser):
    ## Start with empty lists of what we have seen on the page.
    def __init__(self):
        super().__init__()
        self.stack, self.headings, self.ids, self.navs, self.problems = [], [], [], [], []
        self.lang = self.title = None
        self.counts = {"main": 0, "header": 0, "footer": 0, "h1": 0}
        self.first_link = None
        self.text_stack = []
        self.in_title = False

    ## Note ids, headings, landmarks, labels and anything that breaks an accessibility rule when a tag opens.
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.in_title = True
        if tag in self.counts:
            self.counts[tag] += 1
        if tag in ("h1", "h2", "h3"):
            self.headings.append(int(tag[1]))
        if tag == "nav":
            self.navs.append(a.get("aria-label"))
        if tag == "a" and self.first_link is None:
            self.first_link = a.get("href")
        if tag == "th" and a.get("scope") != "col":
            self.problems.append("th without scope")
        if tag == "input" and not (a.get("aria-label") or a.get("aria-labelledby")):
            self.problems.append("input without a label")
        if tag == "div" and a.get("role") == "group" and not (a.get("aria-label") and a.get("tabindex") == "0"):
            self.problems.append("scrollable table group needs aria-label and tabindex=0")
        if tag in ("button", "a"):
            self.text_stack.append([tag, a.get("aria-label"), ""])
        if tag == "img" and "alt" not in a:
            self.problems.append("img without alt")

    ## When a button or link closes, report it if it ended up with no name.
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag in ("button", "a") and self.text_stack:
            t, label, text = self.text_stack.pop()
            if not (label or text.strip()):
                self.problems.append(f"empty {t} (no accessible name)")

    ## Collect the text inside the title and inside buttons and links.
    def handle_data(self, data):
        if self.in_title:
            self.title = (self.title or "") + data
        for item in self.text_stack:
            item[2] += data


## Check WCAG-related structure on every built page. Returns problems.
def check_structure() -> list:
    problems = []
    for p in sorted(OUT.glob("*.html")):
        text = p.read_text(encoding="utf-8")
        f = Facts()
        f.feed(text)
        pre = f"{p.name}: "
        problems += [pre + x for x in f.problems]
        if f.lang != "en":
            problems.append(pre + "missing lang=en")
        if not (f.title or "").strip():
            problems.append(pre + "missing page title")
        for k in ("main", "header", "footer", "h1"):
            if f.counts[k] != 1:
                problems.append(pre + f"expected exactly one <{k}>, found {f.counts[k]}")
        if f.first_link != "#content" or "id=\"content\"" not in text:
            problems.append(pre + "first link must be a skip link to #content")
        labels = [x for x in f.navs]
        if None in labels or len(set(labels)) != len(labels):
            problems.append(pre + f"every <nav> needs a unique aria-label: {labels}")
        prev = 0
        for h in f.headings:
            if h - prev > 1:
                problems.append(pre + f"heading level jumps from h{prev} to h{h}")
            prev = h
        for m in re.finditer(r'aria-(?:controls|labelledby)="([^"]+)"', text):
            if f'id="{m.group(1)}"' not in text:
                problems.append(pre + f"aria reference to missing id {m.group(1)}")
        if "<script" in text and "role=\"status\"" not in text:
            problems.append(pre + "no live region for search status")
    return problems


## Entry point.
def main() -> int:
    chapters = build()
    print(f"Built {len(chapters)} chapters into {OUT}")
    if "--check" in sys.argv:
        problems, stats = check(chapters)
        print(f"{stats['chapters']} chapters, {stats['sections']} sections, {stats['words']} words, about {stats['minutes']} minutes to read; {stats['contrast_pairs']} contrast pairs checked")
        for p in problems:
            print("PROBLEM:", p)
        print(f"{len(problems)} problem(s)")
        return 1 if problems else 0
    print(f"Open {OUT / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
