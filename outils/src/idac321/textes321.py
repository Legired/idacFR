# Textes 3.21 : scans FText / tables / bytecode sur la 3.21 (base + patch), diff du locres 3.00 → 3.21,
# puis liste des textes japonais encore inconnus (ni 1.50 … ni 3.00). Copie adaptée de idac300/textes300.py.
import json, re, sys, collections, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'@RACINE@\idac150\outils-pak'); sys.path.insert(0, r'@RACINE@\idac321')
os.chdir(r'@RACINE@\idac150\outils-pak')
from connu import charger, regle2
from pak import Pak, locres
from pakc import Jeu
import scan, scan2
I7 = '@RACINE@/idac170/'; I2 = '@RACINE@/idac210/'; I = '@RACINE@/idac321/'
from pakc import PakC
class Deux:
    def __init__(s, base, patch): s.b, s.p = base, patch; s.ents = dict(base.ents); s.ents.update(patch.ents)
    def get(s, n): return s.p.get(n) if n in s.p.ents else s.b.get(n)
_D = '@JEU@/3.21/App/DAC/WindowsNoEditor/GameProject/Content/Paks/'; _k = open(I + 'clef.txt').read().strip()
J = Deux(PakC(_D + 'GameProject-WindowsNoEditor.pak', _k), PakC(_D + 'GameProject-WindowsNoEditor_0_P.pak', _k))   # 3.21 : base + patch
scan.Pak = scan2.Pak = lambda path: J
if not os.path.exists(I + 'ftext-321.json'): scan.scan('x', I + 'ftext-321.json')
if not os.path.exists(I + 'ftext3-321.json'): scan2.scan('x', I + 'ftext3-321.json')
if not os.path.exists(I + 'ftext4-bytecode-321.json'):
    def zstr(d, i, u16):
        if u16:
            j = i
            while d[j:j + 2] != b'\0\0': j += 2
            return d[i:j].decode('utf-16le'), j + 2
        j = d.index(b'\0', i); return d[i:j].decode('latin1'), j + 1
    out = []
    for n in [n for n in J.ents if n.endswith('.uexp') and '/IND/' in n and ('/UI/' in n or 'Blueprint' in n)]:
        d = J.get(n); i = d.find(b'\x29\x01')
        while i >= 0:
            try:
                k = i + 2; t = d[k]
                if t in (0x1f, 0x34):
                    src, k = zstr(d, k + 1, t == 0x34); t2 = d[k]
                    if t2 in (0x1f, 0x34):
                        key, k = zstr(d, k + 1, t2 == 0x34); t3 = d[k]
                        if t3 in (0x1f, 0x34):
                            ns, k = zstr(d, k + 1, t3 == 0x34); out.append([ns, key, src, n])
            except Exception: pass
            i = d.find(b'\x29\x01', i + 1)
    json.dump(out, open(I + 'ftext4-bytecode-321.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
tr = charger(); cor = json.load(open('corrections.json', encoding='utf-8'))
for k, v in json.load(open('traductions-bytecode.json', encoding='utf-8')).items(): tr.setdefault(k, v)
for f in (I7 + 'traductions-170.json', I2 + 'traductions-210.json', '@RACINE@/idac231/traductions-231.json', '@RACINE@/idac271/traductions-271.json', '@RACINE@/idac280/traductions-280.json', '@RACINE@/idac300/traductions-300.json'):
    for k, v in json.load(open(f, encoding='utf-8')).items(): tr.setdefault(k, v)
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def connu(s): return bool(cor.get(s) or tr.get(s) or regle2(s))
P2 = PakC('@JEU@/3.00/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak', _k)   # référence 3.00
L = 'GameProject/Content/Localization/Game/ja/Game.locres'
a = locres(P2.get(L)); b = locres(J.get(L))
LD = {'nouvelles': [[ns, k, v] for (ns, k), v in b.items() if (ns, k) not in a],
      'modifiees': [[ns, k, a[(ns, k)], v] for (ns, k), v in b.items() if (ns, k) in a and a[(ns, k)] != v]}
json.dump(LD, open(I + 'locres-diff.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('locres : nouvelles', len(LD['nouvelles']), 'modifiées', len(LD['modifiees']))
src = collections.Counter(); qui = collections.defaultdict(set)
def note(s, ns):
    if s and JP.search(s) and not connu(s): src[s] += 1; qui[s].add(ns)
for ns, k, v in LD['nouvelles']: note(v, ns)
for ns, k, ja1, v in LD['modifiees']: note(v, ns)
for ns, k, s in json.load(open(I + 'ftext-321.json', encoding='utf-8'))['texts']: note(s, ns)
D = json.load(open(I + 'ftext3-321.json', encoding='utf-8'))
for ns, k, s, f in D['ftext']:
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', s): note(s, ns)
for ns, k, s in D['st']: note(s, ns)
for ns, k, s, f in json.load(open(I + 'ftext4-bytecode-321.json', encoding='utf-8')):
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', s): note(s, ns)
vus = set(json.load(open(I2 + 'pak-textes-sans-traduction.json', encoding='utf-8')))
vus |= {e['ja'] for e in json.load(open('@RACINE@/idac231/uniques-231.json', encoding='utf-8'))}
vus |= {e['ja'] for e in json.load(open('@RACINE@/idac271/uniques-271.json', encoding='utf-8'))}
vus |= {e['ja'] for e in json.load(open('@RACINE@/idac280/uniques-280.json', encoding='utf-8'))}
vus |= {e['ja'] for e in json.load(open('@RACINE@/idac300/uniques-300.json', encoding='utf-8'))}
for f in (I7 + 'pak-textes-sans-traduction.json',): vus |= set(json.load(open(f, encoding='utf-8')))
nv = [s for s in src if s not in vus]
print('textes japonais non traduits', len(src), 'vraiment nouveaux', len(nv), 'caractères', sum(len(s) for s in nv))
c = collections.Counter(); [c.update(qui[s]) for s in nv]; print(c.most_common(25))
json.dump([{'i': i, 'ja': s, 'ns': sorted(qui[s])} for i, s in enumerate(nv)], open(I + 'uniques-321.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
