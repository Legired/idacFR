"""Seconde passe : pour chaque image traduite, compare la couleur du texte d'origine et celle du texte français.
Pixels « texte d'origine » : changés entre l'original et la version FR, pris dans l'original ; « texte FR » : les mêmes pris dans la version FR.
On compare la luminance et la teinte médianes des pixels clairs et sombres (remplissage / contour) et on classe par écart."""
import os, sys, glob, json, numpy as np, colorsys
from PIL import Image
ICI = r'@RACINE@\idac170\ui'
def stats(px):
    if len(px) < 20: return None
    l = px.mean(1); clair = px[l >= np.percentile(l, 60)]; sombre = px[l <= np.percentile(l, 25)]
    return np.median(clair, 0), np.median(sombre, 0)
def teinte(c):
    h, s, v = colorsys.rgb_to_hsv(*(np.array(c) / 255)); return h, s, v
res = []
for fam in sorted(os.listdir(os.path.join(ICI, 'familles'))):
    for f in sorted(glob.glob(os.path.join(ICI, 'familles', fam, '*.png'))):
        b = os.path.basename(f)
        o = np.array(Image.open(os.path.join(ICI, 'in', b)).convert('RGBA')).astype(int); n = np.array(Image.open(f).convert('RGBA').resize((o.shape[1], o.shape[0]))).astype(int)
        diff = np.abs(o[..., :3] - n[..., :3]).max(-1) > 40
        ch_o = diff & (o[..., 3] > 200); ch_n = diff & (n[..., 3] > 200)
        # en plus : texte posé sur du transparent (l'original a de l'alpha là où la FR n'en a pas, et inversement)
        ch_o |= (o[..., 3] > 200) & (n[..., 3] < 60); ch_n |= (n[..., 3] > 200) & (o[..., 3] < 60)
        so, sn = stats(o[ch_o][:, :3]), stats(n[ch_n][:, :3])
        if not so or not sn: res.append((0, fam, b, 'pas de texte mesurable')); continue
        (co, do_), (cn, dn) = so, sn
        e_clair = np.abs(co - cn).mean(); e_sombre = np.abs(do_ - dn).mean()
        ho, hn = teinte(co), teinte(cn); dh = min(abs(ho[0] - hn[0]), 1 - abs(ho[0] - hn[0])) * (min(ho[1], hn[1]) > 0.25)
        score = e_clair + 0.6 * e_sombre + 200 * dh
        res.append((round(float(score), 1), fam, b, 'clair %s→%s  sombre %s→%s' % (co.astype(int).tolist(), cn.astype(int).tolist(), do_.astype(int).tolist(), dn.astype(int).tolist())))
res.sort(key=lambda r: -r[0])
json.dump(res, open(os.path.join(ICI, 'controle', 'couleurs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for r in res[:int(sys.argv[1]) if len(sys.argv) > 1 else 40]: print(r)
print(len(res))
