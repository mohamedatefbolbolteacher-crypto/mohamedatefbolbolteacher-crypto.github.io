#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SEO overlay: normalise <head> on every page of the site (brand-first titles,
single set of social meta, canonical, robots, JSON-LD) and rebuild sitemap.xml.

Idempotent: safe to run after any page build. It never touches <body>.
Usage: python3 seo_overlay.py [repo_dir]
"""
import os, re, sys, json, html as htmllib

REPO = sys.argv[1] if len(sys.argv) > 1 else "/workspace/site/repo"
BASE = "https://mohamedatefbolbolteacher-crypto.github.io"
BRAND = "دار بلبل | حكايات التاريخ"
BRAND_OLD = ["دار بلبل — حكايات التاريخ", "دار بلبل | حكايات التاريخ", "دار بلبل"]
TODAY = "2026-12-29"
KEY = "مذكرات ومراجعات دراسات اجتماعية"

SOCIALS = [
    "https://www.youtube.com/@MohamedAtefBolbol",
    "https://www.facebook.com/profile.php?id=61597871936280",
    "https://www.tiktok.com/@mohamed_atef_bolbol",
    "https://www.instagram.com/mohamed.atef.bolbol/",
    "https://www.threads.com/@mohamed.atef.bolbol",
    "https://whatsapp.com/channel/0029Vb9eQrL42Dci9u357p1B",
]

def unescape(s):
    return htmllib.unescape(s).strip()

def clean_brand(t):
    t = unescape(t)
    for b in BRAND_OLD:
        t = t.replace(b + " — ", "").replace(b + " | ", "").replace(b + " – ", "")
        if t.startswith(b):
            t = t[len(b):].lstrip(" —|–")
        if t.endswith(b):
            t = t[:-len(b)].rstrip(" —|–")
    return t.strip(" —|–")

STOP = {"في","من","على","إلى","الى","حتى","مع","عن","و","أو","ثم","عام","بعد","قبل","دورها","أن","إن","ما","لا","كل","بين","خلال","عبر"}

def shorten(t, limit):
    if len(t) <= limit:
        return t
    cut = t[:limit].rsplit(" ", 1)[0]
    toks = cut.split()
    while toks and (toks[-1] in STOP or toks[-1].endswith("—")):
        toks.pop()
    return " ".join(toks).rstrip(" —|،,:")

FIXED = {
    "index.html": ("home", f"{BRAND} — {KEY} وتاريخ", None),
    "term1.html": ("page", f"{BRAND} — مراجعة دراسات اجتماعية: الترم الأول كله", None),
    "nile.html": ("page", f"{BRAND} — مناهج النيل (NEIS): مذكرات دراسات اجتماعية", None),
    "about.html": ("page", f"{BRAND} — محمد عاطف بلبل، مدرس دراسات اجتماعية وتاريخ", None),
    "faq.html": ("page", f"{BRAND} — الأسئلة الشائعة عن المذكرات والباقات", None),
    "credits.html": ("page", f"{BRAND} — المصادر والتراخيص", None),
}

def page_kind(rel):
    if rel == "index.html":
        return "home"
    if rel.startswith("grade/"):
        return "grade"
    if rel.startswith("preview/"):
        return "preview"
    if rel.startswith("lesson/"):
        return "lesson"
    return "page"

DEFAULT_DESC = {
    "home": f"{BRAND} — {KEY} وتاريخ لكل الصفوف من رابعة ابتدائي للبكالوريا، مع أ. محمد عاطف بلبل: بوكليتات شرح وعروض وفيديوهات وتقييمات محلولة ونماذج امتحانات.",
    "grade": f"{BRAND} — دروس الصف بالتفصيل مع عيّنات مجانية من كل ملف.",
    "preview": f"{BRAND} — معاينة مجانية لدرس من دروس الترم.",
    "lesson": f"{BRAND} — درس من دروس الترم مع عيّنة مجانية من الملفات.",
    "page": f"{BRAND} — {KEY} وتاريخ مع أ. محمد عاطف بلبل.",
}

def build_jsonld(url, kind, title, desc, extra_name=None):
    graph = [
        {"@type": "Organization", "@id": BASE + "/#org",
         "name": BRAND, "alternateName": ["دار بلبل"],
         "url": BASE + "/", "logo": BASE + "/favicon.png", "image": BASE + "/og-image.jpg",
         "description": f"{KEY} وتاريخ: بوكليتات شرح وعروض وفيديوهات وتقييمات محلولة ونماذج امتحانات.",
         "founder": {"@id": BASE + "/#person"}, "areaServed": "EG", "inLanguage": "ar",
         "sameAs": SOCIALS},
        {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/",
         "name": BRAND, "inLanguage": "ar", "publisher": {"@id": BASE + "/#org"},
         "about": {"@id": BASE + "/#person"}},
        {"@type": "Person", "@id": BASE + "/#person", "name": "محمد عاطف بلبل",
         "alternateName": ["Mohamed Atef Bolbol", "محمد عاطف عرفات"],
         "jobTitle": "مدرس دراسات اجتماعية وتاريخ",
         "description": "مدرس دراسات اجتماعية وتاريخ للابتدائي والإعدادي والثانوي، أكتر من ست سنين تدريس في مدارس دولية وخاصة.",
         "url": BASE + "/about.html", "image": BASE + "/og-image.jpg",
         "knowsAbout": ["الدراسات الاجتماعية", "التاريخ", "الجغرافيا"], "knowsLanguage": "ar",
         "sameAs": SOCIALS, "worksFor": {"@id": BASE + "/#org"}},
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
         "inLanguage": "ar", "isPartOf": {"@id": BASE + "/#website"},
         "about": {"@id": BASE + "/#org"},
         "publisher": {"@id": BASE + "/#org"}},
    ]
    return {"@context": "https://schema.org", "@graph": graph}

HEAD_STRIP = [
    r'<title>.*?</title>\s*',
    r'<meta[^>]+name="description"[^>]*>\s*',
    r'<meta[^>]+name="author"[^>]*>\s*',
    r'<meta[^>]+name="robots"[^>]*>\s*',
    r'<meta[^>]+name="google-site-verification"[^>]*>\s*',
    r'<meta[^>]+property="og:[^"]*"[^>]*>\s*',
    r'<meta[^>]+name="twitter:[^"]*"[^>]*>\s*',
    r'<link[^>]+rel="canonical"[^>]*>\s*',
    r'<script[^>]+application/ld\+json[^>]*>.*?</script>\s*',
]

def process(rel):
    path = os.path.join(REPO, rel)
    s = open(path, encoding="utf-8").read()
    m = re.search(r'<head[^>]*>(.*?)</head>', s, re.S | re.I)
    if not m:
        return None
    head_inner = m.group(1)
    # capture the page's own wording before stripping
    t0 = re.search(r'<title>(.*?)</title>', head_inner, re.S)
    d0 = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', head_inner)
    raw_title = clean_brand(t0.group(1)) if t0 else ""
    raw_desc = unescape(d0.group(1)) if d0 else ""
    kind = page_kind(rel)
    if not raw_desc or raw_desc.startswith(BRAND):
        raw_desc = ""
    # title
    if rel in FIXED:
        title = FIXED[rel][1]
    elif raw_title and raw_title != BRAND:
        rest = shorten(raw_title, 78 if kind in ("lesson", "preview") else 60)
        if kind == "grade" and "دراسات" not in rest:
            rest = rest + " — دراسات اجتماعية"
        title = f"{BRAND} — {rest}"
    else:
        title = f"{BRAND} — {KEY}"
    # description
    if raw_desc:
        desc = raw_desc
        if "دراسات اجتماعية" not in desc:
            desc = desc.rstrip(".") + f" — {KEY}."
        if not desc.startswith(BRAND):
            desc = f"{BRAND} — {desc}"
    else:
        desc = DEFAULT_DESC[kind]
    desc = shorten(desc, 300)
    url = f"{BASE}/" if rel == "index.html" else f"{BASE}/{rel}"
    ld = json.dumps(build_jsonld(url, kind, title, desc), ensure_ascii=False, indent=1)
    extra = '<meta name="google-site-verification" content="4pKHYLk8iUj82TiXHD_Yrr3o_1Xbkx_LHwOfWuJe2OY">\n' if rel == "index.html" else ""
    block = f"""<title>{title}</title>
<meta name="description" content="{desc}">
{extra}<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="author" content="محمد عاطف بلبل">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.jpg">
<meta property="og:image:alt" content="{BRAND} — أ. محمد عاطف بلبل">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE}/og-image.jpg">
<script type="application/ld+json">
{ld}
</script>
"""
    new_head = head_inner
    for pat in HEAD_STRIP:
        new_head = re.sub(pat, "", new_head, flags=re.S | re.I)
    new_head = new_head.rstrip() + "\n" + block
    s = s[:m.start(1)] + new_head + s[m.end(1):]
    open(path, "w", encoding="utf-8").write(s)
    return rel, title

def html_files():
    out = []
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in (".git", "assets", "files", "node_modules")]
        for f in files:
            if f.endswith(".html") and f != "404.html":
                rel = os.path.relpath(os.path.join(root, f), REPO).replace(os.sep, "/")
                out.append(rel)
    return sorted(out)

def sitemap(files):
    prio = {"index.html": ("1.0", "daily"), "term1.html": ("0.9", "weekly")}
    items = []
    for rel in files:
        url = f"{BASE}/" if rel == "index.html" else f"{BASE}/{rel}"
        if rel in prio:
            p, c = prio[rel]
        elif rel.startswith("grade/"):
            p, c = "0.8", "weekly"
        elif rel.startswith("preview/"):
            p, c = "0.6", "monthly"
        else:
            p, c = "0.5", "monthly"
        items.append(f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{TODAY}</lastmod>\n"
                     f"    <changefreq>{c}</changefreq>\n    <priority>{p}</priority>\n  </url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(items) + "\n</urlset>\n")
    open(os.path.join(REPO, "sitemap.xml"), "w", encoding="utf-8").write(xml)
    return len(items)

if __name__ == "__main__":
    files = html_files()
    done = [process(f) for f in files]
    done = [d for d in done if d]
    n = sitemap(files)
    print(f"pages: {len(done)}  sitemap urls: {n}")
    for rel, t in done:
        print(" -", rel, "|", t)
