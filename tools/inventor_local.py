"""Controle local de la signature avant mise en ligne (sans le Worker Cloudflare).

Reassemble les GIF comme le fait tools/worker_src.js (meme logique que boucleDelta / boucleChiffres /
complication) a partir d'un dossier de tuiles (defaut ../gc_inventor), pour une heure donnee,
puis ecrit renders/local/signature_locale.html qui pointe sur ces fichiers locaux.
Rien n'est ecrit dans le dossier de tuiles lui-meme (il sera publie tel quel).
Usage : py tools/inventor_local.py [dossier_tuiles] [AAAA-MM-JJTHH:MM:SS]
"""
import os, sys, json, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'gc_inventor'))
T = datetime.datetime.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.datetime.now()
OUT = os.path.join(HERE, '..', 'renders', 'local'); os.makedirs(OUT, exist_ok=True)

rb = lambda p: open(os.path.join(SRC, p.lstrip('/')), 'rb').read()
rj = lambda p: json.load(open(os.path.join(SRC, p.lstrip('/'))))
def delai(b, cs): b = bytearray(b); b[4] = cs & 255; b[5] = (cs >> 8) & 255; return bytes(b)
clamp = lambda cs: max(2, round(cs))
coller = lambda m: b''.join(m) + b'\x3b'

def boucle_delta(nom, n, unite, i0, premier, dernier):
    d, idx = rb(f'/{nom}/d.bin'), rj(f'/{nom}/d.json')
    out = [rb(f'/{nom}/head.bin'), delai(rb(f'/{nom}/k/{i0}.bin'), clamp(premier))]
    for k in range(n):
        o, l = idx[(i0 + k) % n]
        out.append(delai(d[o:o + l], clamp(dernier) if k == n - 1 else unite))
    return coller(out)

def boucle_chiffres(nom, n, i0, premier, unite, dernier):
    noop, b, idx = rb('/dig/noop.bin'), rb(f'/dig/{nom}.bin'), rj(f'/dig/{nom}.json')
    out = [rb('/dig/head.bin')]
    def poser(i, cs):
        o, l = idx[i % n]; reste = clamp(cs); first = True
        while reste > 0:
            part = min(reste, 60000); out.append(delai(b[o:o + l] if first else noop, part)); first = False; reste -= part
    poser(i0, premier)
    for k in range(1, n): poser(i0 + k, unite)
    poser(i0, dernier)
    return coller(out)

h, m, s, cs = T.hour, T.minute, T.second, T.microsecond // 10000
ms = T.microsecond // 1000; r = ms % 500
files = {
    'hm.gif': boucle_delta('hm', 720, 6000, (h % 12) * 60 + m, (60 - s) * 100 - cs, s * 100 + cs),
    'tb.gif': boucle_delta('tb', 120, 50, s * 2 + (1 if ms >= 500 else 0), 50 - r // 10, r // 10),
    'ss.gif': boucle_chiffres('ss', 60, s, 100 - cs, 100, cs),
    'mm.gif': boucle_chiffres('mm', 60, m, (60 - s) * 100 - cs, 6000, s * 100 + cs),
    'hh.gif': boucle_chiffres('hh', 24, h, ((60 - m) * 60 - s) * 100 - cs, 360000, (m * 60 + s) * 100 + cs),
}
jd = (datetime.date(T.year, T.month, T.day).weekday())
lune = int((((T.timestamp() * 1000 - datetime.datetime(2000, 1, 6, 18, 14, tzinfo=datetime.timezone.utc).timestamp() * 1000) / 86400000) % 29.530588853) / 29.530588853 * 30) % 30
dec = round(T.astimezone().utcoffset().total_seconds() / 3600) % 24
comp = {'day': f'/day/{jd}.gif', 'date': f'/date/{T.day}.gif', 'month': f'/month/{T.month - 1}_{T.year % 4}.gif',
        'pr': f'/pr/{h}.gif', 'moon': f'/moon/{lune}.gif', 'sun': f'/sun/{T.month:02d}{T.day:02d}_{dec}.gif'}
for k, p in comp.items(): files[f'c_{k}.gif'] = rb(p)
for k, v in files.items(): open(os.path.join(OUT, k), 'wb').write(v)

# HTML : meme gabarit que sig_gc.py, URLs locales
os.environ['RB_OUT'] = SRC
src = open(os.path.join(HERE, 'sig_gc.py'), encoding='utf-8').read().split("BASE='https://")[0]
g = {}; exec(compile(src, 'sig_gc.py', 'exec'), g)
rel = os.path.relpath(SRC, OUT).replace('\\', '/')
def local(kind, x):
    if kind == 's': return f'{rel}/s/{x}.png'
    if kind == 'g': return f'{rel}/s/colon.png' if x == 'colon' else f'{x}.gif'
    return f'{x}.gif' if x in ('hm', 'tb') else f'c_{x}.gif'
open(os.path.join(OUT, 'signature_locale.html'), 'w', encoding='utf-8').write(g['build'](local, 'Signature locale (controle)'))
print('ok', T.isoformat(timespec='seconds'), {k: len(v) for k, v in files.items() if k in ('hm.gif', 'tb.gif')})
