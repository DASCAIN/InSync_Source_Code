"""
Parse DASCAIN-Medium-drafts markdown (from PDF) into per-article records for DascainInsightPost.
"""
from __future__ import annotations

import re
from html import escape
from pathlib import Path

import markdown

from dascain_site import defaults

CONTENT_DIR = Path(__file__).resolve().parent / 'content'
DEFAULT_MD = CONTENT_DIR / 'insights_full.md'

SLUG_BY_TITLE_PREFIX = [
    ('Three Rulebooks', 'mas-eu-ai-act-sr-11-7-compared'),
    ('Five Checks Before You Trust', 'five-checks-credit-scorecard-production'),
    ('Build vs Buy', 'build-vs-buy-custom-ai-banking'),
    ('GenAI Copilots', 'genai-copilots-banks-pilot-to-production'),
]


def _slug_for_title(title: str) -> str | None:
    for prefix, slug in SLUG_BY_TITLE_PREFIX:
        if title.startswith(prefix) or prefix in title:
            return slug
    return None


def _split_articles(md_text: str) -> list[str]:
    chunks = re.split(r'(?m)^# ', md_text)
    articles = []
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        articles.append('# ' + chunk)
    return articles


def _takeaways_to_html(takeaways: list[str]) -> str:
    if not takeaways:
        return ''
    items = ''.join(f'<li>{escape(item)}</li>' for item in takeaways)
    return f'<ul>{items}</ul>'


def _parse_article(md_block: str) -> dict | None:
    lines = md_block.splitlines()
    if not lines or not lines[0].startswith('# '):
        return None
    title = lines[0][2:].strip()
    slug = _slug_for_title(title)
    if not slug:
        return None

    idx = 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    subtitle_parts = []
    while idx < len(lines):
        line = lines[idx]
        if line.startswith('## ') or line.startswith('#'):
            break
        if line.strip():
            subtitle_parts.append(line.strip())
        elif subtitle_parts:
            break
        idx += 1
    subtitle = ' '.join(subtitle_parts).strip()

    body_lines = lines[idx:]
    body_md = '\n'.join(body_lines).strip()
    medium_tags = ''
    tag_match = re.search(
        r'Suggested Medium tags:\s*(.+?)(?:\n\n|\Z)',
        body_md,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if tag_match:
        medium_tags = tag_match.group(1).strip().replace('\n', ' ')
        body_md = body_md[: tag_match.start()].strip()

    body_html = markdown.markdown(
        body_md,
        extensions=['extra', 'nl2br', 'sane_lists'],
        output_format='html5',
    )

    seed = next((p for p in defaults.DEFAULT_INSIGHTS if p['slug'] == slug), None)

    return {
        'slug': slug,
        'title': title,
        'subtitle': subtitle,
        'body_html': body_html,
        'medium_tags': medium_tags,
        'key_takeaways_html': _takeaways_to_html(seed['key_takeaways']) if seed else '',
        'category': seed['category'] if seed else '',
        'summary': seed['summary'] if seed else subtitle[:500],
        'key_takeaways': seed['key_takeaways'] if seed else [],
        'order': seed['order'] if seed else 0,
        'status': 'Published',
        'author': 'DASCAIN',
        'publish_date_label': 'December 2026',
        'read_time': '12 min read' if slug == 'mas-eu-ai-act-sr-11-7-compared' else (
            '10 min read' if slug == 'five-checks-credit-scorecard-production' else (
                '11 min read' if slug == 'build-vs-buy-custom-ai-banking' else '13 min read'
            )
        ),
    }


def load_articles_from_markdown(md_path: Path | None = None) -> list[dict]:
    path = md_path or DEFAULT_MD
    md_text = path.read_text(encoding='utf-8')
    articles = []
    for block in _split_articles(md_text):
        parsed = _parse_article(block)
        if parsed:
            articles.append(parsed)
    return articles