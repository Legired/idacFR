# Diff des textes 2.10 contre ce qui est déjà traduit (1.50 + 1.70), par texte source japonais ; diff du locres 1.70 → 2.10
import json, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from connu import charger, regle2
from pak import Pak, locres
I7 = '@RACINE@/idac170/'; I = '@RACINE@/idac210/'
tr = charger(); cor = json.load(open('corrections.json', encoding='utf-8'))
for k, v in json.load(open('traductions-bytecode.json', encoding='utf-8')).items(): tr.setdefault(k, v)
for k, v in json.load(open(I7 + 'traductions-170.json', encoding='utf-8')).items(): tr.setdefault(k, v)
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
def connu(s): return bool(cor.get(s) or tr.get(s) or regle2(s))
P7 = Pak(r'@JEU@\1.70\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
P2 = Pak(r'@JEU@\2.10\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
L = 'GameProject/Content/Localization/Game/ja/Game.locres'
a = locres(P7.get(L)); b = locres(P2.get(L))
LD = {'nouvelles': [[ns, k, v] for (ns, k), v in b.items() if (ns, k) not in a],
      'modifiees': [[ns, k, a[(ns, k)], v] for (ns, k), v in b.items() if (ns, k) in a and a[(ns, k)] != v]}
json.dump(LD, open(I + 'locres-diff.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('locres : nouvelles', len(LD['nouvelles']), 'modifiées', len(LD['modifiees']))
src = collections.Counter(); qui = collections.defaultdict(set)
def note(s, ou, ns):
    if s and JP.search(s) and not connu(s): src[s] += 1; qui[s].add(ns)
for ns, k, v in LD['nouvelles']: note(v, 'locres', ns)
for ns, k, ja1, v in LD['modifiees']: note(v, 'locres', ns)
for ns, k, s in json.load(open(I + 'ftext-210.json', encoding='utf-8'))['texts']: note(s, 'ft', ns)
D = json.load(open(I + 'ftext3-210.json', encoding='utf-8'))
for ns, k, s, f in D['ftext']:
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', s): note(s, 'ft3', ns)
for ns, k, s in D['st']: note(s, 'st', ns)
for ns, k, s, f in json.load(open(I + 'ftext4-bytecode-210.json', encoding='utf-8')):
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', s): note(s, 'bc', ns)
# textes déjà vus en 1.70 sans traduction (bouche-trous, debug, paroles) : non nouveaux
vus170 = set()
for ns, k, s in json.load(open(I7 + 'ftext-170.json', encoding='utf-8'))['texts']: vus170.add(s)
D7 = json.load(open(I7 + 'ftext3-170.json', encoding='utf-8'))
for r in D7['ftext']: vus170.add(r[2])
for r in D7['st']: vus170.add(r[2])
for r in json.load(open(I7 + 'ftext4-bytecode-170.json', encoding='utf-8')): vus170.add(r[2])
nv = [s for s in src if s not in vus170]
print('textes japonais non traduits', len(src), 'dont déjà présents (non traduits) en 1.70', len(src) - len(nv), 'vraiment nouveaux', len(nv), 'caractères', sum(len(s) for s in nv))
c = collections.Counter(); [c.update(qui[s]) for s in nv]; print(c.most_common(25))
json.dump([{'i': i, 'ja': s, 'ns': sorted(qui[s])} for i, s in enumerate(nv)], open(I + 'uniques-210.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
