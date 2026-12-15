#!/usr/bin/env python3
"""sitemap.xml + robots.txt für the-gesamtschau.de erzeugen (seit 2026-12-02, nur Standardbibliothek).

Läuft automatisch: nach jedem Video-Release (video-production: tgfc.web) und in der GitHub Action (stündlich/bei
Push). Seiten: Startseite, Neuigkeiten, Nutzungsbedingungen, Datenschutz, Impressum. Die Startseite trägt das neueste
Video als Video-Eintrag (Google Video-Sitemap) – Daten aus videos.json.
Dazu (seit 2026-12-15) alle Videoseiten video/<key>/<lang>.html mit hreflang-Alternativen und Video-Eintrag sowie
die Übersichten video/<lang>.html – Liste aus video/pages.json (video-production: tgfc.videopage).
Nicht aufgenommen: Anmeldeseiten (noindex) und artikel/ (bewusst unverlinkte Medium-Quellen).
Adresse ohne www (www leitet nur weiter).

    python3 make_sitemap.py
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

BASE = "https://the-gesamtschau.de/"
HERE = Path(__file__).resolve().parent
PAGES = [("", "weekly", "1.0"), ("blog.html", "weekly", "0.7"), ("terms.html", "yearly", "0.2"),
         ("privacy.html", "yearly", "0.2"), ("impressum.html", "yearly", "0.2")]


def load(name):
    p = HERE / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def hl(lang):
    return {"zh-hans": "zh-Hans", "zh-hant": "zh-Hant"}.get(lang, lang)


def main():
    posts = load("posts.json") or []
    videos = (load("videos.json") or {}).get("videos", [])
    v = videos[0] if videos else None
    newest_post = max((p.get("date", "") for p in posts), default="")
    newest_video = (v or {}).get("published", "")[:10]
    lastmod = {"": max(newest_post, newest_video), "blog.html": newest_post}

    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
           ' xmlns:video="http://www.google.com/schemas/sitemap-video/1.1"'
           ' xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path, freq, prio in PAGES:
        out.append("  <url>")
        out.append(f"    <loc>{BASE}{path}</loc>")
        if lastmod.get(path):
            out.append(f"    <lastmod>{lastmod[path]}</lastmod>")
        out.append(f"    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>")
        if path == "" and v and v.get("thumb") and v.get("mp4"):
            lang = "en" if "en" in v["mp4"] else next(iter(v["mp4"]))
            title = (v.get("title") or {}).get(lang, "The Gesamtschau")
            desc = (v.get("description") or {}).get(lang, title)
            out += ["    <video:video>",
                    f"      <video:thumbnail_loc>{escape(BASE + v['thumb'])}</video:thumbnail_loc>",
                    f"      <video:title>{escape(title[:100])}</video:title>",
                    f"      <video:description>{escape(desc[:2048])}</video:description>",
                    f"      <video:content_loc>{escape(v['mp4'][lang])}</video:content_loc>"]
            if v.get("duration"):
                out.append(f"      <video:duration>{int(v['duration'])}</video:duration>")
            if newest_video:
                out.append(f"      <video:publication_date>{newest_video}</video:publication_date>")
            out += ["      <video:family_friendly>yes</video:family_friendly>",
                    "      <video:uploader info=\"https://the-gesamtschau.de/\">Alex Markowetz</video:uploader>",
                    "    </video:video>"]
        out.append("  </url>")
    vp = load("video/pages.json") or {}
    langs_of = {}
    for o in vp.get("overviews", []):
        langs_of[o] = o.rsplit("/", 1)[1][:-5]
    for o in vp.get("overviews", []):
        out += ["  <url>", f"    <loc>{BASE}{o}</loc>", "    <changefreq>weekly</changefreq>", "    <priority>0.6</priority>"]
        out += [f'    <xhtml:link rel="alternate" hreflang="{hl(l)}" href="{BASE}{u}" />' for u, l in langs_of.items()]
        out.append("  </url>")
    for p in vp.get("pages", []):
        out += ["  <url>", f"    <loc>{BASE}{p['loc']}</loc>"]
        if p.get("lastmod"):
            out.append(f"    <lastmod>{p['lastmod']}</lastmod>")
        out.append("    <priority>0.6</priority>")
        out += [f'    <xhtml:link rel="alternate" hreflang="{hl(l)}" href="{BASE}{u}" />' for l, u in p["alternates"].items()]
        if p.get("thumb") and (p.get("mp4") or p.get("yt")):
            out += ["    <video:video>",
                    f"      <video:thumbnail_loc>{escape(BASE + p['thumb'])}</video:thumbnail_loc>",
                    f"      <video:title>{escape(p['title'][:100])}</video:title>",
                    f"      <video:description>{escape(p['description'][:2048])}</video:description>",
                    (f"      <video:content_loc>{escape(p['mp4'])}</video:content_loc>" if p.get("mp4") else
                     f"      <video:player_loc>https://www.youtube.com/embed/{p['yt']}</video:player_loc>")]
            if p.get("duration"):
                out.append(f"      <video:duration>{p['duration']}</video:duration>")
            if p.get("lastmod"):
                out.append(f"      <video:publication_date>{p['lastmod']}</video:publication_date>")
            out += ["      <video:family_friendly>yes</video:family_friendly>", "    </video:video>"]
        out.append("  </url>")
    out.append("</urlset>")
    (HERE / "sitemap.xml").write_text("\n".join(out) + "\n", encoding="utf-8")
    (HERE / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /tiktok-callback.html\nDisallow: /oauth-callback.html\n\n"
        f"Sitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print(f"sitemap.xml: {len(PAGES)} Seiten + {len((load('video/pages.json') or {}).get('pages', []))} Videoseiten" + (f", Video {v['id']}" if v and v.get("thumb") else ", kein Video"))


if __name__ == "__main__":
    main()
