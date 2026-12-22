"""Tampons de chat (Common/ChatStamp) : bulle blanche + texte noir japonais -> texte français.
Usage : python stamps.py <in> <sortie> [filtre]"""
import sys, os, json, re, difflib
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '@RACINE@')
import bulles
from uitexte import POLICES
bulles.FONT = POLICES['gothique_b']; bulles._fc.clear()

ICI = os.path.dirname(os.path.abspath(__file__))
DICO = json.load(open(os.path.join(ICI, 'dico.json'), encoding='utf-8'))
JA = re.compile('[\u3040-\u30ff\u3400-\u9fff]')
def _n(s): return re.sub(r'[\s\.,、。・…‥:：!！?？~～ー\-]', '', s or '')
NORM = {_n(k): v for k, v in DICO.items()}

def trad(t):
    if t in DICO: return DICO[t]
    k = _n(t)
    if k in NORM: return NORM[k]
    m = difflib.get_close_matches(k, list(NORM), 1, 0.86)
    return NORM[m[0]] if m else None

ZONES = {}
for l in open(os.path.join(ICI, 'zones.jsonl'), encoding='utf-8'):
    d = json.loads(l); ZONES[d['image']] = d['zones']

def traiter(src, dst, manq):
    nom = os.path.basename(src)
    zs = [z for z in ZONES.get(nom, []) if JA.search(z['texte'] or '')]
    if not zs: return 'sans'
    vert = sum(z['sens'] == 'v' for z in zs) * 2 >= len(zs)
    zs.sort(key=lambda z: (-z['xyxy'][0], z['xyxy'][1]) if vert else (z['xyxy'][1], z['xyxy'][0]))
    tout = ''.join(z['texte'] for z in zs)
    fr = trad(tout)
    if fr is None:
        parts = [trad(z['texte']) for z in zs]
        if any(p is None for p in parts):
            manq.write(f"{nom}\t{tout}\n"); return 'manque'
        fr = ' '.join(p for p in parts if p)
    im = Image.open(src).convert('RGBA'); a = np.array(im); rgb = a[..., :3].copy(); al = a[..., 3]
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    x1 = min(z['xyxy'][0] for z in zs); y1 = min(z['xyxy'][1] for z in zs); x2 = max(z['xyxy'][2] for z in zs); y2 = max(z['xyxy'][3] for z in zs)
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    # intérieur de la bulle : pixels clairs connectés, texte compris (fermeture), sans le contour noir
    clair = ((g > 170) & (al > 0)).astype(np.uint8)
    boite = np.zeros_like(clair); boite[y1:y2, x1:x2] = 1
    n, lab = cv2.connectedComponents(np.maximum(clair, 0).astype(np.uint8))
    ids, cnt = np.unique(lab[boite.astype(bool) & (clair > 0)], return_counts=True)
    if len(ids) == 0: return 'bulle?'
    inter = (lab == ids[np.argmax(cnt)]).astype(np.uint8)
    # bouche les trous laissés par les lettres
    cs, _ = cv2.findContours(inter, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    plein = np.zeros_like(inter); cv2.drawContours(plein, cs, -1, 1, -1)
    texte = ((g < 170) & (plein > 0)).astype(np.uint8)
    texte = cv2.dilate(texte, np.ones((5, 5), np.uint8))
    texte &= cv2.erode(plein, np.ones((3, 3), np.uint8))
    # les lettres hors de la composante principale (bulles hachurées) : tout pixel sombre dans les boîtes de texte
    for z in zs:
        a1, b1, a2, b2 = z['xyxy']; a1, b1 = max(0, a1 - 6), max(0, b1 - 6)
        texte[b1:b2 + 6, a1:a2 + 6] |= cv2.dilate((g[b1:b2 + 6, a1:a2 + 6] < 200).astype(np.uint8), np.ones((5, 5), np.uint8))
        plein[b1:b2, a1:a2] = 1
    # fond uni seulement : les tampons texturés (carbone, métal, rouge) iront à l'effaceur IA
    fond = np.zeros(g.shape, bool); fond[max(0, y1 - 18):y2 + 18, max(0, x1 - 18):x2 + 18] = True
    fond &= (texte == 0) & (al > 0)
    if fond.sum() and ((g[fond] > 215).mean() < 0.85 or (a[..., 0].astype(int) - a[..., 2].astype(int))[fond].std() > 12):
        manq.write(f"{nom}\tTEXTURE\t{fr}\n"); return 'texture'
    rgb = cv2.inpaint(rgb, texte * 255, 7, cv2.INPAINT_TELEA)
    # mise en page dans l'intérieur, rétréci pour laisser une marge
    k = max(9, int(min(x2 - x1, y2 - y1, 300) * 0.0) + int(min(plein.shape) * 0.035)) | 1
    zone = cv2.erode(plein, np.ones((k, k), np.uint8)).astype(bool)
    if zone.sum() < 400: zone = plein.astype(bool)
    ys, xs = np.where(zone)
    cx, cy = int(xs.mean()), int(ys.mean())
    # la ponctuation française (« ! », « ? », « … ») reste collée au mot précédent (espace insécable)
    mots = []
    for w in fr.split():
        if mots and re.fullmatch(r'[!?:;…»‼⁉]+|\.\.\.', w): mots[-1] += '\u00a0' + w
        elif mots and mots[-1] == '«': mots[-1] += '\u00a0' + w
        else: mots.append(w)
    res = None
    for t in range(72, 13, -1):
        r = bulles.essai(zone, mots, t, cx, cy)
        if r: res = (t, r); break
    if not res:
        coupe = [x for w in mots for x in (bulles.couper(w) if len(w) >= 8 else [w])]
        for t in range(40, 9, -1):
            r = bulles.essai(zone, coupe, t, cx, cy)
            if r: res = (t, r); break
    if not res: manq.write(f"{nom}\tTROP LONG\t{fr}\n"); return 'long'
    t, (lignes, lh) = res
    out = Image.fromarray(np.dstack([rgb, al]))
    d = ImageDraw.Draw(out); f = bulles.police(t)
    for txt, c, top in lignes:
        d.text((c, top + lh // 2), txt.replace('\u00a0', ' '), font=f, fill=(0, 0, 0, 255), anchor='mm')
    out.save(dst); return 'ok'

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; filtre = sys.argv[3] if len(sys.argv) > 3 else 'ChatStamp'
    os.makedirs(dst, exist_ok=True)
    from collections import Counter
    c = Counter()
    with open(os.path.join(dst, '_manquants.txt'), 'w', encoding='utf-8') as manq:
        for f in sorted(os.listdir(src)):
            if filtre in f and f.endswith('.png'):
                try: c[traiter(os.path.join(src, f), os.path.join(dst, f), manq)] += 1
                except Exception as e: c['erreur'] += 1; manq.write(f"{f}\tERREUR {e}\n")
    print(dict(c))
