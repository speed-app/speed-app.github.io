"""Finds the translatable text in the English pages.

A segment is the inner HTML of an innermost block (paragraph, heading, list
item, caption, menu link), or one of a few attributes such as alt text.
"""
import re

PAGES = ['index.html', 'support.html', 'privacy.html']
# The same in every language.
KEEP = {'Speed', 'Mint', 'Race', 'Amber', 'Ice', 'iPhone', 'Android', 'mph', 'km/h', '© 2026 David Haygarth'}
ATTRS = re.compile(r'((?:alt|aria-label)=")([^"]+)(")')
META = re.compile(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]+)(")')
INLINE = r'(?:a|strong|em|b|small|span|br|code)'
# An element whose contents hold only text and inline tags.
UNIT = re.compile(
    rf'(<(?P<tag>title|h1|h2|h3|p|li|dt|dd|figcaption|summary|div|a|span|button)\b[^>]*>)'
    rf'(?P<body>(?:[^<]|</?{INLINE}\b[^>]*>)*?)(</(?P=tag)>)')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def wanted(body):
    text = re.sub(r'<[^>]+>', '', body)
    return bool(re.search(r'[A-Za-z]{2}', text)) and '<small>' not in body


# A segment made only of inline elements, such as a link in a list.
PARTS = re.compile(rf'(<(?P<tag>{INLINE})\b[^>]*>)((?:(?!</?(?P=tag)\b).)*)(</(?P=tag)>)')


def rewrite(html, translate):
    """Passes every segment through `translate` and returns the new page."""
    whole = translate

    def translate(s):
        if s in KEEP or not wanted(s):
            return s
        if not PARTS.sub('', s).strip():
            return PARTS.sub(lambda m: m[1] + translate(m[3]) + m[4], s)
        return whole(s)

    def unit(m):
        body = m['body']
        if not wanted(body):
            return m[0]
        return m[1] + translate(norm(body)) + m[4]
    head, sep, rest = html.partition('</head>')
    head = re.sub(r'(<title>)([^<]+)(</title>)', lambda m: m[1] + translate(norm(m[2])) + m[3], head)
    attr = lambda m: m[1] + translate(norm(m[2])) + m[3]
    head = META.sub(attr, head)
    # Attributes come after, so a segment's own links are left whole.
    rest = UNIT.sub(unit, rest)
    rest = ATTRS.sub(attr, rest)
    return head + sep + rest


def segments(html):
    seen = {}
    rewrite(html, lambda s: seen.setdefault(s, s))
    return list(seen)
