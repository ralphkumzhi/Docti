from __future__ import annotations

import html
import math
import re
from pathlib import Path

ROOT = Path(__file__).parent
ESSAYS_DIR = ROOT / "essays"
OUT_DIR = ROOT / "articles"
INDEX_FILE = ROOT / "index.html"
RSS_FILE = ROOT / "rss.xml"

SITE_URL = "https://ralphkumzhi.github.io/docti"  # Replace once live, no trailing slash

START_MARKER = "<!-- ARTICLES_START -->"
END_MARKER = "<!-- ARTICLES_END -->"


def parse_markdown_essay(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    meta: dict[str, str] = {}
    body = raw

    fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.DOTALL)
    if fm_match:
        for line in fm_match.group(1).splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                meta[key.strip().lower()] = val.strip()
        body = fm_match.group(2)

    words = len(re.findall(r"\b\w+\b", body))
    read_mins = max(1, math.ceil(words / 220))

    blocks = [b.strip() for b in re.split(r"\n\s*\n", body.strip()) if b.strip()]
    html_parts: list[str] = []

    for block in blocks:
        if block.startswith("## "):
            html_parts.append(f"<h2>{inline_md(block[3:].strip())}</h2>")
        elif block.startswith("> "):
            quote_text = " ".join(line.lstrip("> ").strip() for line in block.splitlines())
            html_parts.append(f"<blockquote>{inline_md(quote_text)}</blockquote>")
        elif block == "---":
            html_parts.append("<hr />")
        else:
            para = " ".join(line.strip() for line in block.splitlines())
            html_parts.append(f"<p>{inline_md(para)}</p>")

    slug = path.stem
    return {
        "slug": slug,
        "title": meta.get("title", slug.replace("-", " ").title()),
        "date": meta.get("date", ""),
        "excerpt": meta.get("excerpt", ""),
        "author": meta.get("author", "Frederick Ralph-Kumzhi"),
        "read_mins": read_mins,
        "body_html": "\n        ".join(html_parts),
    }


def inline_md(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"`(.+?)`", r"<code>\1</code>", escaped)
    return escaped


def render_article_page(essay: dict) -> str:
    meta_line = (
        f"{html.escape(essay['date'])} &middot; {essay['read_mins']} min read"
        if essay["date"]
        else f"{essay['read_mins']} min read"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(essay['title'])} — Docti</title>
  <link rel="icon" type="image/png" href="../favicon.png" />
  <meta name="theme-color" content="#141414" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Docti" />
  <meta property="og:title" content="{html.escape(essay['title'])}" />
  <meta property="og:description" content="{html.escape(essay['excerpt'])}" />
  <meta property="og:image" content="{SITE_URL}/docti-logo.png" />
  <meta property="og:url" content="{SITE_URL}/articles/{essay['slug']}.html" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="alternate" type="application/rss+xml" title="Docti RSS Feed" href="{SITE_URL}/rss.xml" />
  <link rel="stylesheet" href="../styles.css" />
</head>
<body>
  <div id="progress-bar"></div>

  <header>
    <div class="container nav-wrapper">
      <a href="../index.html" class="logo">
        <img src="../docti-logo.png" alt="Docti" />
      </a>
      <nav>
        <a href="../index.html#essays">Essays</a>
        <a href="../about.html">About</a>
        <a href="../index.html#subscribe">Subscribe</a>
      </nav>
    </div>
  </header>

  <main class="container">
    <a href="../index.html" class="back-link">&larr; Back to Essays</a>

    <article>
      <div class="article-header">
        <div class="article-meta">{meta_line}</div>
        <h1>{html.escape(essay['title'])}</h1>
      </div>

      <div class="article-content">
        {essay['body_html']}
        <hr />
        <p class="article-meta">Written by {html.escape(essay['author'])} &middot; Published on Docti</p>
      </div>
    </article>
  </main>

  <footer id="subscribe">
    <div class="container">
      <p>Receive new essays directly in your inbox.</p>
      <a href="../index.html#subscribe" class="subscribe-btn">Subscribe to Docti</a>
      <p class="footer-links"><a href="../rss.xml">RSS Feed</a></p>
      <p class="copyright">&copy; 2026 Docti. All rights reserved.</p>
    </div>
  </footer>

  <script>
    window.addEventListener('scroll', () => {{
      const scrollTop = window.scrollY;
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
      document.getElementById('progress-bar').style.width = progress + '%';
    }});
  </script>
  <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "147962e973154cb98025b738e3c030cd"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


def update_index(essays: list[dict]) -> None:
    if not INDEX_FILE.exists():
        return
    content = INDEX_FILE.read_text(encoding="utf-8")
    if START_MARKER not in content or END_MARKER not in content:
        return

    items = []
    for e in essays:
        meta = (
            f"{html.escape(e['date'])} &middot; {e['read_mins']} min read"
            if e["date"]
            else f"{e['read_mins']} min read"
        )
        items.append(
            f"""      <article class="article-item">
        <div class="article-meta">{meta}</div>
        <h2 class="article-title">
          <a href="articles/{e['slug']}.html">{html.escape(e['title'])}</a>
        </h2>
        <p class="article-excerpt">{html.escape(e['excerpt'])}</p>
      </article>"""
        )

    replacement = f"{START_MARKER}\n" + "\n".join(items) + f"\n      {END_MARKER}"
    updated = re.sub(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        replacement,
        content,
        flags=re.DOTALL,
    )
    INDEX_FILE.write_text(updated, encoding="utf-8")


def generate_rss(essays: list[dict]) -> None:
    items = []
    for e in essays:
        link = f"{SITE_URL}/articles/{e['slug']}.html"
        items.append(
            f"""    <item>
      <title>{html.escape(e['title'])}</title>
      <link>{link}</link>
      <guid>{link}</guid>
      <description>{html.escape(e['excerpt'])}</description>
      <pubDate>{html.escape(e['date'])}</pubDate>
    </item>"""
        )

    rss = f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0">
  <channel>
    <title>Docti — Literature &amp; Essays</title>
    <link>{SITE_URL}/</link>
    <description>Notes on literature, quiet observation, and the written word.</description>
    <language>en-us</language>
{chr(10).join(items)}
  </channel>
</rss>
"""
    RSS_FILE.write_text(rss, encoding="utf-8")


def main() -> None:
    ESSAYS_DIR.mkdir(exist_ok=True)
    OUT_DIR.mkdir(exist_ok=True)

    md_files = sorted(ESSAYS_DIR.glob("*.md"), reverse=True)
    essays = [parse_markdown_essay(p) for p in md_files]

    for essay in essays:
        (OUT_DIR / f"{essay['slug']}.html").write_text(
            render_article_page(essay),
            encoding="utf-8",
        )

    update_index(essays)
    generate_rss(essays)
    print(f"Built {len(essays)} essay(s) into {OUT_DIR.relative_to(ROOT)}/ and updated rss.xml")


if __name__ == "__main__":
    main()
