#!/usr/bin/env python3
"""Régénère blog/index.html, sitemap.xml et la section Articles de llms.txt
à partir des fichiers blog/*.html. Aucun article n'est modifié."""
import re, html, glob, os, json

ROOT = os.path.dirname(os.path.abspath(__file__)) + "/"
BASE = "https://scanalis.fr/"

def meta(p):
    h = open(p, encoding="utf-8").read()
    title = re.search(r"<title>(.*?)</title>", h, re.S).group(1)
    title = html.unescape(title).replace(" | Scanalis", "").strip()
    d = re.search(r'<meta name="description" content="([^"]*)"', h)
    date = re.search(r'<meta property="article:published_time" content="([^"]*)"', h)
    return {"file": os.path.basename(p), "title": title,
            "desc": html.unescape(d.group(1)) if d else "",
            "date": date.group(1) if date else "2026-01-01"}

arts = [meta(p) for p in glob.glob(ROOT + "blog/*.html") if not p.endswith("index.html")]
arts.sort(key=lambda a: a["date"], reverse=True)

# --- sitemap
old = open(ROOT + "sitemap.xml", encoding="utf-8").read() if os.path.exists(ROOT + "sitemap.xml") else ""
m = re.search(r"<loc>https://scanalis\.fr/</loc>\s*<lastmod>([^<]*)</lastmod>", old)
home_last = m.group(1) if m else "2026-12-24"
newest = arts[0]["date"] if arts else home_last
urls = [(BASE, home_last, "monthly", "1.0"), (BASE + "blog/", newest, "weekly", "0.7")]
urls += [(BASE + "blog/" + a["file"], a["date"], "monthly", "0.8") for a in arts]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for loc, last, freq, pr in urls:
    sm += f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{last}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{pr}</priority>\n  </url>\n"
sm += "</urlset>\n"
open(ROOT + "sitemap.xml", "w", encoding="utf-8").write(sm)

# --- llms.txt
ll = open(ROOT + "llms.txt", encoding="utf-8").read()
sec = "## Articles\n\n" + "".join(f"- [{a['title']}]({BASE}blog/{a['file']}) : {a['desc']}\n" for a in arts) + "\n"
if re.search(r"^## Articles\n", ll, re.M):
    ll = re.sub(r"## Articles\n.*?(?=\n## |\Z)", sec.rstrip("\n") + "\n", ll, count=1, flags=re.S)
else:
    ll = ll.replace("## Méthode et limites", sec + "## Méthode et limites", 1)
open(ROOT + "llms.txt", "w", encoding="utf-8").write(ll)

# --- blog/index.html (même CSS que l'accueil)
idx = open(ROOT + "index.html", encoding="utf-8").read()
style = re.search(r"<style>.*?</style>", idx, re.S).group(0)
e = lambda s: html.escape(s, quote=True)
T = "Articles Scanalis : preuve d'effacement et mémoire des IA"
D = "Articles de Scanalis sur la non-rémanence des données en mémoire des IA, l'effacement, l'anonymisation et les preuves techniques."
U = BASE + "blog/"
months = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
def fr(d):
    y, mo, da = d.split("-"); return f"{int(da)} {months[int(mo)-1]} {y}"
items = "".join(
  f'<a class="bl-i" href="{a["file"]}"><time datetime="{a["date"]}">{fr(a["date"])}</time><h2>{html.escape(a["title"], quote=False)}</h2><p>{html.escape(a["desc"], quote=False)}</p></a>\n'
  for a in arts)
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": U + "#webpage", "url": U, "name": T,
      "description": D, "inLanguage": "fr-FR", "isPartOf": {"@id": BASE + "#website"},
      "mainEntity": {"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": BASE + "blog/" + a["file"], "name": a["title"]} for i, a in enumerate(arts)]}}
page = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(T)}</title>
<meta name="description" content="{e(D)}">
<link rel="canonical" href="{U}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<meta name="theme-color" content="#0B1220">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Scanalis">
<meta property="og:locale" content="fr_FR">
<meta property="og:url" content="{U}">
<meta property="og:title" content="{e(T)}">
<meta property="og:description" content="{e(D)}">
<meta property="og:image" content="{BASE}og-image.png">
<meta name="twitter:card" content="summary_large_image">
{style}
<style>
.bl{{max-width:720px;margin:0 auto;padding:132px 28px 72px}}
.bl h1{{font-family:var(--serif);font-size:clamp(30px,4.6vw,48px);line-height:1.1;letter-spacing:-1px;color:var(--ink);margin:0 0 36px}}
.bl-i{{display:block;padding:24px 0;border-top:1px solid var(--border);text-decoration:none;color:inherit}}
.bl-i time{{font-family:var(--mono);font-size:12px;color:var(--ink3)}}
.bl-i h2{{font-size:clamp(21px,2.6vw,27px);margin:8px 0 8px}}
.bl-i p{{color:var(--ink2);margin:0}}
.bl-i:hover h2{{color:var(--accentd)}}
@media(max-width:600px){{.bl{{padding:104px 20px 56px}}}}
</style>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
</head>
<body>
<nav>
  <div class="nav-i">
    <a href="{BASE}" class="logo">Scan<span>alis</span></a>
    <div class="nav-right">
      <ul class="nav-links">
        <li><a href="{BASE}#probleme">Le problème</a></li>
        <li><a href="{BASE}#tests">Nos tests</a></li>
        <li><a href="{BASE}#contact">Contact</a></li>
      </ul>
      <a href="mailto:contact@scanalis.fr" class="nav-cta">Nous écrire</a>
    </div>
  </div>
</nav>
<main class="bl">
<div class="eyebrow">Articles</div>
<h1>Preuve d'effacement et mémoire des IA</h1>
{items}</main>
<footer>
  <div class="wrap">
    <div class="foot-i">
      <div>
        <div class="foot-logo">Scan<span>alis</span></div>
        <p class="foot-l">Preuve technique pour les systèmes IA &middot; Vannes, Bretagne, France<br>SIRET 99946660000015 &middot; RC Pro Cyber Hiscox SA</p>
      </div>
      <div class="foot-r">&laquo;&nbsp;Le hash ne ment pas.&nbsp;&raquo;</div>
    </div>
  </div>
</footer>
</body>
</html>
"""
open(ROOT + "blog/index.html", "w", encoding="utf-8").write(page)
print(len(arts), "article(s)")
