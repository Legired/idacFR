# Images 3.21 (exp, puis ui/comic quand l'extraction sera finie) identiques pixel à pixel à un original déjà traduit
# dans une version antérieure -> on reprend la traduction validée. Sortie : reprises-321.json {png 3.21: chemin trad}
import os, sys, json, hashlib, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
R = '@RACINE@/'
def h(p): return hashlib.md5(np.array(Image.open(p).convert('RGBA')).tobytes()).hexdigest()
idx = {}
for v in ('idac150', 'idac170', 'idac210', 'idac231', 'idac271', 'idac280', 'idac300'):
    for orig, trad in (('ui/in', 'ui/valide'), ('ui/in-nouveau', 'ui/valide'), ('comic/in-nouveau', 'comic/valide-bd'), ('exp/in', 'ui/valide'), ('comic/in', 'comic/final')):
        O, T = R + v + '/' + orig, R + v + '/' + trad
        if not (os.path.isdir(O) and os.path.isdir(T)): continue
        tr = set(os.listdir(T))
        for f in os.listdir(O):
            if f in tr and f.endswith('.png'):
                try: idx.setdefault(h(O + '/' + f), T + '/' + f)
                except Exception: pass
print('originaux traduits indexés', len(idx))
res = {}
for cat in sys.argv[1:]:
    D = R + 'idac321/' + cat + '/in-nouveau/'
    for f in sorted(os.listdir(D)):
        k = h(D + f)
        if k in idx: res[cat + '/' + f] = idx[k]
json.dump(res, open(R + 'idac321/reprises-321.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res)); [print(k.rsplit('__', 1)[1], '<-', v.replace(R, '')) for k, v in res.items()]
