"""Builds the site in every language: python3 tools/build.py

The English pages in the top folder are the originals: edit those. The pages
in /fr, /de and so on are written by this script from lang/<code>.json, which
maps each piece of English to its translation. After changing English text,
change its entry in each lang file too; the build stops if one is missing.
"""
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from pages import PAGES, rewrite  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://speed-app.github.io/'
# Code: name, and the word for "language" read out by screen readers.
LANGUAGES = {
    'en': ('English', 'Language'),
    'fr': ('Français', 'Langue'),
    'de': ('Deutsch', 'Sprache'),
    'es': ('Español', 'Idioma'),
    'pt': ('Português', 'Idioma'),
    'it': ('Italiano', 'Lingua'),
    'ru': ('Русский', 'Язык'),
}
PICKER = re.compile(r'\n *<!-- languages -->.*?<!-- /languages -->', re.S)
LINKS = re.compile(r'\n<!-- alternates -->.*?<!-- /alternates -->', re.S)


def folder(code):
    return '' if code == 'en' else code + '/'


def address(code, page):
    return SITE + folder(code) + ('' if page == 'index.html' else page)


def picker(code, page):
    up = '' if code == 'en' else '../'
    name, word = LANGUAGES[code]

    def flag(c):
        return f'<img src="{up}img/flags/{c}.svg" width="24" height="16" alt="">'
    items = ''
    for c, (label, _) in LANGUAGES.items():
        href = up + folder(c) + ('' if page == 'index.html' else page) or './'
        here = ' aria-current="true"' if c == code else ''
        items += f'\n        <li><a href="{href}" lang="{c}" hreflang="{c}"{here}>{flag(c)}{label}</a></li>'
    return f'''
    <!-- languages -->
    <details class="languages notranslate" translate="no">
      <summary aria-label="{word}: {name}">{flag(code)}{name}</summary>
      <ul>{items}
      </ul>
    </details>
    <!-- /languages -->'''


def alternates(code, page):
    lines = [f'<link rel="canonical" href="{address(code, page)}">']
    lines += [f'<link rel="alternate" hreflang="{c}" href="{address(c, page)}">' for c in LANGUAGES]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{address("en", page)}">')
    return '\n<!-- alternates -->\n' + '\n'.join(lines) + '\n<!-- /alternates -->'


def finish(html, code, page):
    """Adds the parts that differ by language but are not translated text."""
    html = html.replace('<html lang="en">', f'<html lang="{code}">')
    html = re.sub(r'(<meta property="og:url" content=")[^"]+', lambda m: m[1] + address(code, page), html)
    if code != 'en':
        # Browsers offer to turn these pages back into the reader's own language,
        # which spoils them. The English pages can still be translated.
        html = html.replace(f'<html lang="{code}">', f'<html lang="{code}" translate="no" class="notranslate">')
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="google" content="notranslate">')
        html = re.sub(r'(?<=["\s,])(?=(?:img/|fonts/|site\.))', '../', html)
    if code == 'ru':
        html = html.replace('fonts/saira-latin.woff2', 'fonts/exo2-cyrillic.woff2')
    menu_end = html.index('</nav>') + len('</nav>')
    html = html[:menu_end] + picker(code, page) + html[menu_end:]
    return html.replace('\n</head>', alternates(code, page) + '\n</head>')


def main():
    english = {p: LINKS.sub('', PICKER.sub('', (ROOT / p).read_text())) for p in PAGES}
    texts = {c: json.loads((ROOT / f'lang/{c}.json').read_text()) for c in LANGUAGES if c != 'en'}
    missing, used, built = set(), set(), {}
    for code in LANGUAGES:
        for page, html in english.items():
            def translate(s):
                used.add(s)
                if s not in texts[code]:
                    missing.add((code, s))
                return texts[code].get(s, s)
            if code != 'en':
                html = rewrite(html, translate)
            built[folder(code) + page] = finish(html, code, page)
    if missing:
        sys.exit('No translation, nothing written:\n' + '\n'.join(f'  {c}: {s}' for c, s in sorted(missing)))
    for code, text in texts.items():
        for s in text.keys() - used:
            print(f'lang/{code}.json: no longer used: {s}')
    for path, html in built.items():
        (ROOT / path).parent.mkdir(exist_ok=True)
        (ROOT / path).write_text(html)
    print(f'{len(built)} pages written')


main()
