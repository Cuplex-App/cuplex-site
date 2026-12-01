#!/usr/bin/env python3
"""Genera il sito statico di Cuplex in _site/ (solo libreria standard di Python 3).

    python3 build.py            # genera _site/
    python3 build.py --serve    # genera e apre un server locale su http://localhost:8000

Ogni pagina e' un frammento HTML in content/<lingua>/<pagina>.html, inserito in templates/layout.html.
I testi comuni (menu, piè di pagina, titoli) stanno in content/strings.json; i dati del titolare, le email e i
link stanno in site.json: un valore null diventa un segnaposto evidenziato nella pagina.
"""

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
LANGS = ["it", "en", "fr", "es"]  # la prima e' alla radice del sito, le altre in /<lingua>/
PAGES = ["index", "privacy", "terms", "support"]  # "plus" torna con la 1.1
TOKEN = re.compile(r"\{\{\s*([a-z_:]+)\s*\}\}")


SOCIAL = [
    ("tiktok", "TikTok", "https://www.tiktok.com/@cuplex.app", "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"),
    ("instagram", "Instagram", "https://www.instagram.com/cuplex.app", "M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077"),
    ("facebook", "Facebook", "https://www.facebook.com/cuplexapp", "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z"),
]


def social_links(s):
    items = []
    for key, name, url, d in SOCIAL:
        label = html.escape(s["social_on"].replace("{name}", name), quote=True)
        items.append(
            f'<li><a href="{url}" rel="noopener noreferrer" target="_blank" aria-label="{label}" title="{html.escape(name)}">'
            f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path fill="currentColor" d="{d}"/></svg></a></li>'
        )
    return "".join(items)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def page_href(lang, page, from_lang):
    """Link relativo alla pagina `page` in `lang`, visto da una pagina in `from_lang`."""
    prefix = "" if from_lang == LANGS[0] else "../"
    folder = "" if lang == LANGS[0] else f"{lang}/"
    name = "" if page == "index" else f"{page}.html"
    return f"{prefix}{folder}{name}" or "./"


class Renderer:
    def __init__(self, site, strings):
        self.site = site
        self.strings = strings
        self.unresolved = {}

    def placeholder(self, lang, key):
        label = self.strings[lang]["placeholders"].get(key) or self.strings[LANGS[0]]["placeholders"][key]
        self.unresolved.setdefault(key, self.strings[LANGS[0]]["placeholders"][key])
        return f'<mark class="todo">[{html.escape(label)}]</mark>'

    def value(self, lang, key):
        if key not in self.site["values"]:
            raise SystemExit(f"Segnaposto sconosciuto: {{{{{key}}}}} ({lang})")
        return self.site["values"][key]

    def token(self, lang, match, root):
        name = match.group(1)
        if name == "root":
            return root
        if name.startswith("mailto:"):
            key = name[len("mailto:"):]
            v = self.value(lang, key)
            if not v:
                return self.placeholder(lang, key)
            e = html.escape(v)
            return f'<a href="mailto:{e}">{e}</a>'
        if name.startswith("link:"):
            key = name[len("link:"):]
            v = self.value(lang, key)
            if not v:
                return self.placeholder(lang, key)
            e = html.escape(v)
            return f'<a href="{e}">{e}</a>'
        if name == "last_updated":
            return html.escape(self.site["last_updated"])
        v = self.value(lang, name)
        return html.escape(v) if v else self.placeholder(lang, name)

    def fill(self, lang, text, root=""):
        return TOKEN.sub(lambda m: self.token(lang, m, root), text)


def nav(lang, page, s):
    items = [("index", s["nav_home"]), ("privacy", s["nav_privacy"]), ("terms", s["nav_terms"]),
             ("support", s["nav_support"])]
    out = []
    for p, label in items:
        current = ' aria-current="page"' if p == page else ""
        out.append(f'<li><a href="{page_href(lang, p, lang)}"{current}>{html.escape(label)}</a></li>')
    return "\n          ".join(out)


def lang_switch(lang, page, strings):
    out = []
    for l in LANGS:
        s = strings[l]
        current = ' aria-current="true"' if l == lang else ""
        out.append(
            f'<li><a href="{page_href(l, page, lang)}" lang="{l}" hreflang="{l}"{current}>'
            f'<abbr title="{html.escape(s["language_name"])}">{l.upper()}</abbr></a></li>'
        )
    return "\n          ".join(out)


def alternates(page, base_url):
    if not base_url:
        return ""
    base = base_url.rstrip("/") + "/"
    out = []
    for l in LANGS:
        folder = "" if l == LANGS[0] else f"{l}/"
        name = "" if page == "index" else f"{page}.html"
        out.append(f'<link rel="alternate" hreflang="{l}" href="{base}{folder}{name}">')
    out.append(f'<link rel="alternate" hreflang="x-default" href="{base}{"" if page == "index" else page + ".html"}">')
    return "\n  ".join(out)


OG_LOCALES = {"it": "it_IT", "en": "en_US", "fr": "fr_FR", "es": "es_ES"}
OG_IMAGE = "assets/img/og-image.png"  # 1200x630
BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
        "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "Bingbot", "CCBot"]


def page_url(base, lang, page):
    folder = "" if lang == LANGS[0] else f"{lang}/"
    return f"{base}{folder}{'' if page == 'index' else page + '.html'}"


def seo_head(lang, page, meta, strings, base):
    """Canonical, Open Graph, Twitter Card e (solo in home) dati strutturati."""
    if not base:
        return ""
    e = lambda v: html.escape(v, quote=True)
    url = page_url(base, lang, page)
    out = [
        f'<link rel="canonical" href="{url}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Cuplex">',
        f'<meta property="og:title" content="{e(meta["title"])}">',
        f'<meta property="og:description" content="{e(meta["description"])}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{base}{OG_IMAGE}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{e(strings[lang]["og_image_alt"])}">',
        f'<meta property="og:locale" content="{OG_LOCALES[lang]}">',
    ]
    out += [f'<meta property="og:locale:alternate" content="{OG_LOCALES[l]}">' for l in LANGS if l != lang]
    out += [
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(meta["title"])}">',
        f'<meta name="twitter:description" content="{e(meta["description"])}">',
        f'<meta name="twitter:image" content="{base}{OG_IMAGE}">',
    ]
    if page == "index":
        graph = [
            {"@type": "Organization", "@id": f"{base}#organization", "name": "Cuplex",
             "legalName": "KamarinaWeb di Lupo Domenico", "url": base, "logo": f"{base}assets/img/icon-512.png",
             "email": "hello@cuplex.app", "sameAs": [s[2] for s in SOCIAL]},
            {"@type": "WebSite", "@id": f"{base}#website", "name": "Cuplex", "url": base,
             "inLanguage": LANGS, "publisher": {"@id": f"{base}#organization"}},
            {"@type": "MobileApplication", "@id": f"{url}#app", "name": "Cuplex",
             "description": meta["description"], "url": url, "inLanguage": lang,
             "operatingSystem": "iOS 18", "applicationCategory": "HealthApplication",
             "image": f"{base}{OG_IMAGE}", "publisher": {"@id": f"{base}#organization"},
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}},
        ]
        data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
        out.append(f'<script type="application/ld+json">{data.replace("</", "<\\/")}</script>')
    return "\n  ".join(out)


def robots_txt(base):
    lines = ["# Cuplex: il sito e' pubblico, i crawler dei motori di ricerca e degli assistenti AI sono i benvenuti.",
             "User-agent: *", "Allow: /", ""]
    for bot in BOTS:
        lines += [f"User-agent: {bot}", "Allow: /", ""]
    lines.append(f"Sitemap: {base}sitemap.xml")
    return "\n".join(lines) + "\n"


def sitemap_xml(base):
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for page in PAGES:
        for lang in LANGS:
            rows.append("  <url>")
            rows.append(f"    <loc>{page_url(base, lang, page)}</loc>")
            for l in LANGS:
                rows.append(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{page_url(base, l, page)}"/>')
            rows.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url(base, LANGS[0], page)}"/>')
            rows.append("  </url>")
    rows.append("</urlset>")
    return "\n".join(rows) + "\n"


def llms_txt(base, strings):
    """Riassunto per gli assistenti AI (https://llmstxt.org): link alle pagine in tutte le lingue."""
    out = ["# Cuplex", "",
           "> Cuplex is a private diary for couples on iPhone (iOS 18+): shared moments, private ratings revealed together, "
           "a couple's game, a shared cycle calendar and Apple Health. No servers of our own, no tracking, adults only.", "",
           "Available in Italian, English, French and Spanish. Contact: hello@cuplex.app.", ""]
    for lang in LANGS:
        out += [f"## {strings[lang]['language_name']}", ""]
        for page in PAGES:
            m = strings[lang]["pages"][page]
            out.append(f"- [{m['title']}]({page_url(base, lang, page)}): {m['description']}")
        out.append("")
    return "\n".join(out)


def check_links(path, text):
    """Controlla che i link interni (relativi, .html o cartelle) puntino a file generati."""
    missing = []
    for href in re.findall(r'href="([^"#:?]+)(?:#[^"]*)?"', text):
        if href.startswith(("http", "mailto", "//")):
            continue
        target = (path.parent / href).resolve()
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            missing.append(href)
    return missing


def build():
    site = load_json(ROOT / "site.json")
    strings = load_json(ROOT / "content" / "strings.json")
    layout = (ROOT / "templates" / "layout.html").read_text(encoding="utf-8")
    r = Renderer(site, strings)

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    if site["values"].get("domain"):
        (OUT / "CNAME").write_text(site["values"]["domain"] + "\n")

    base = (site["values"].get("base_url") or "").rstrip("/")
    base = base + "/" if base else ""
    if base:
        (OUT / "robots.txt").write_text(robots_txt(base), encoding="utf-8")
        (OUT / "sitemap.xml").write_text(sitemap_xml(base), encoding="utf-8")
        (OUT / "llms.txt").write_text(llms_txt(base, strings), encoding="utf-8")

    written = []
    for lang in LANGS:
        s = strings[lang]
        for page in PAGES:
            body = (ROOT / "content" / lang / f"{page}.html").read_text(encoding="utf-8")
            meta = s["pages"][page]
            is_legal = page in ("privacy", "terms")
            draft = ""
            if is_legal and site["draft"]:
                draft = f'<p class="draft-banner" role="note"><strong>{html.escape(s["draft_title"])}</strong> {html.escape(s["draft_text"])}</p>'
            root = "" if lang == LANGS[0] else "../"
            subs = {
                "lang": lang,
                "title": html.escape(meta["title"]),
                "description": html.escape(meta["description"]),
                "root": root,
                "home": page_href(lang, "index", lang),
                "skip": html.escape(s["skip"]),
                "nav_label": html.escape(s["nav_label"]),
                "lang_label": html.escape(s["lang_label"]),
                "nav": nav(lang, page, s),
                "langs": lang_switch(lang, page, strings),
                "alternates": alternates(page, site["values"].get("base_url")),
                "seo": seo_head(lang, page, meta, strings, base),
                "draft": draft,
                "body_class": f"page-{page}",
                "main": r.fill(lang, body, root),
                "footer": r.fill(lang, s["footer"]),
                "social_label": html.escape(s["social_label"]),
                "social": social_links(s),
                "legal_line": r.fill(lang, s["legal_line"]),
                "trademarks": html.escape(s["trademarks"]),
            }
            text = layout
            for k, v in subs.items():
                text = text.replace("{{" + k + "}}", v)
            leftover = TOKEN.findall(text)
            if leftover:
                raise SystemExit(f"Token non sostituiti in {lang}/{page}: {leftover}")
            dest = OUT / ("" if lang == LANGS[0] else lang) / f"{page}.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
            written.append(dest)

    broken = {str(p.relative_to(OUT)): m for p in written if (m := check_links(p, p.read_text(encoding="utf-8")))}
    if broken:
        raise SystemExit(f"Link interni rotti: {broken}")

    print(f"Generate {len(written)} pagine in {OUT.relative_to(ROOT)}/")
    if r.unresolved:
        print("Segnaposto da compilare in site.json:")
        for key, label in sorted(r.unresolved.items()):
            print(f"  - {key}: {label}")
        if not site["draft"]:
            raise SystemExit("site.json ha draft=false ma restano segnaposto: compilali prima di pubblicare.")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server

        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("http://localhost:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
