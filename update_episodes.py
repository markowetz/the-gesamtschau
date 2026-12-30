#!/usr/bin/env python3
"""Fetches the latest episode ID for each language show from Transistor
and updates the data-episode-* attributes in index.html."""

import os
import re
import json
import time
import urllib.error
import urllib.request

API_KEY = os.environ['TRANSISTOR_API_KEY']

SHOWS = {
    'de': '75629',
    'en': '75728',
    'es': '75733',
    'pt': '75730',
    'fr': '75731',
    'ru': '75734',
    # 11 neue Shows (2026-12-13, sq seit 2026-12-30; podcast-production gs_common NEW_LANGS)
    'ja': '86826', 'ko': '86836', 'zh-hans': '86829', 'zh-hant': '86827', 'yue': '86830',
    'tr': '86833', 'fa': '86835', 'hi': '86831', 'id': '86834', 'ar': '86832', 'sq': '86870',
}

episode_ids = {}
for lang, show_id in SHOWS.items():
    url = (
        f'https://api.transistor.fm/v1/episodes'
        f'?show_id={show_id}&status=published&order=desc&pagination[per]=1'
    )
    req = urllib.request.Request(url, headers={'x-api-key': API_KEY})
    for attempt in range(6):          # Transistor: höchstens 10 Anfragen je 10 s → bei 429 warten
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read())
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(10)
    time.sleep(1.1)
    if not data.get('data'):
        print(f'{lang}: no published episodes yet, skipping')
        continue
    episode = data['data'][0]
    attrs = episode['attributes']
    # Extract embed src from embed_html (e.g. <iframe src="https://share.transistor.fm/e/abc1234" ...>)
    embed_html = attrs.get('embed_html', '') or attrs.get('embed_html_dark', '')
    match = re.search(r'src="https://share\.transistor\.fm/e/([^"]+)"', embed_html)
    if match:
        token = match.group(1)
    else:
        # Fallback: use numeric id
        token = episode['id']
    episode_ids[lang] = token
    print(f'{lang}: {token}')

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

for lang, ep_id in episode_ids.items():
    if f'data-episode-{lang}="' not in content:      # neue Sprache: Attribut anlegen
        content = content.replace('data-episode-ru="', f'data-episode-{lang}="" data-episode-ru="', 1)
    content = re.sub(
        rf'data-episode-{lang}="[^"]*"',
        f'data-episode-{lang}="{ep_id}"',
        content,
    )

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('index.html updated.')
