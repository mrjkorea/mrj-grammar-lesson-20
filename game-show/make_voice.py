#!/usr/bin/env python3
"""Build Catchphrase host lines with the locked Oprah A voice id (Fish free model)."""
import json, os, sys, urllib.request
sys.path.insert(0, '/Users/andreclouthier/OpenBot/Shared/tools')
import fish_voice
VOICE = '569c37105c34450d9594b371b71b9fce'  # Oprah A, Catchphrase host
LINES = {
    'intro': "Welcome to Catchphrase! Shout the piece. Ready? Let's play!",
    'ask': "Look at the picture. What's the piece?",
    'correct': "Yes! That's the piece!",
    'wrong': "Oh, not quite. Look at the end of the noun.",
    'final': "What a show! You found the plural s. Great job!",
}
BASE = os.path.dirname(os.path.abspath(__file__))
for name, text in LINES.items():
    out = os.path.join(BASE, 'audio', name + '.mp3')
    if os.path.exists(out) and os.path.getsize(out) > 2000:
        print('cached', name); continue
    body = json.dumps({'text': text, 'reference_id': VOICE, 'format': 'mp3', 'model': fish_voice.DEFAULT_MODEL}).encode()
    req = urllib.request.Request(fish_voice.API, data=body, headers={
        'Authorization': 'Bearer ' + fish_voice.key(), 'Content-Type': 'application/json',
        'model': fish_voice.DEFAULT_MODEL}, method='POST')
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    if len(data) < 2000:
        raise SystemExit('short reply: ' + repr(data[:200]))
    open(out, 'wb').write(data)
    print('wrote', name, len(data))
