"""SpecialClear : texte français écrit dans chaque bulle (image déjà effacée par manga-image-translator, renderer none)."""
import sys, os, json, re
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '@RACINE@'); import bulles
from uitexte import POLICES
bulles.FONT = POLICES['gothique_b']; bulles._fc.clear()
W = '@RACINE@/idac150/specialclear/'
os.makedirs(W + 'out', exist_ok=True)
def mots_fr(fr):
    m = []
    for w in fr.split():
        if m and re.fullmatch(r'[!?:;…»‼⁉]+|\.\.\.', w): m[-1] += '\u00a0' + w
        else: m.append(w)
    return m
for l in open(W + 'regions3.jsonl', encoding='utf-8'):
    d = json.loads(l); f = d['image']
    o = np.array(Image.open(W + 'in/' + f).convert('RGBA')); e = np.array(Image.open(W + 'p3/' + f).convert('RGBA').resize((o.shape[1], o.shape[0])))
    e[..., 3] = o[..., 3]; out = Image.fromarray(e); dr = ImageDraw.Draw(out)
    g = cv2.cvtColor(np.ascontiguousarray(e[..., :3]), cv2.COLOR_RGB2GRAY); H, Wd = g.shape
    zs_ = [z for z in d['zones'] if z['trad'] and z['trad'].strip()]
    for z in d['zones']:
        if not z['trad'] or not z['trad'].strip(): continue
        autres = np.zeros((H, Wd), np.uint8)
        for z_ in d['zones']:
            if z_ is not z: a1, b1, a2, b2 = z_['xyxy']; autres[max(0, b1 - 12):b2 + 12, max(0, a1 - 12):a2 + 12] = 1
        autres = autres.astype(bool)
        OVR = {('Kanata1_9.png', '一方的に情報'): [1033, 895, 1150, 1080]}
        z['xyxy'] = OVR.get((f[38:], z['texte']), z['xyxy'])
        x1, y1, x2, y2 = z['xyxy']; bw, bh = x2 - x1, y2 - y1
        # restes de lettres que l'effacement a ratés : pixels sombres dans la boîte du texte, bouchés sur le papier de la bulle
        cz = g[y1:y2, x1:x2]; pap = np.percentile(cz, 75)
        mk = np.zeros((H, Wd), np.uint8); mk[y1:y2, x1:x2] = cv2.dilate((cz < pap - 35).astype(np.uint8), np.ones((5, 5), np.uint8))
        if mk.sum():
            e[..., :3] = cv2.inpaint(np.ascontiguousarray(e[..., :3]), mk, 5, cv2.INPAINT_TELEA); out.paste(Image.fromarray(np.ascontiguousarray(e[y1:y2, x1:x2, :3])), (x1, y1)); g = cv2.cvtColor(np.ascontiguousarray(e[..., :3]), cv2.COLOR_RGB2GRAY)
        X1, Y1, X2, Y2 = max(0, x1 - 120), max(0, y1 - 60), min(Wd, x2 + 120), min(H, y2 + 60)
        loc = g[Y1:Y2, X1:X2]; core = g[y1:y2, x1:x2]
        fond = np.median(core); seuil = fond - 18   # papier de la bulle : proche de la teinte au centre de la zone effacée
        m = (cv2.GaussianBlur(loc, (5, 5), 0) >= seuil).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab = cv2.connectedComponents(m)
        cy_, cx_ = (y1 + y2) // 2 - Y1, (x1 + x2) // 2 - X1
        idx = lab[cy_, cx_]
        zone = np.zeros((H, Wd), bool)
        clair = np.zeros((H, Wd), bool)
        if idx: clair[Y1:Y2, X1:X2] = cv2.erode((lab == idx).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))).astype(bool)
        if idx and (lab == idx).sum() < 3.5 * bw * bh:
            b = (lab == idx).astype(np.uint8); cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            pl = np.zeros_like(b); cv2.drawContours(pl, cs, -1, 1, -1)
            pl = cv2.erode(pl, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
            zone[Y1:Y2, X1:X2] = pl.astype(bool)
        if (zone & ~autres).sum() < bw * bh * 0.9:   # bulle introuvable : la colonne d'origine élargie
            ex = int(bw * 1.0); zone[:] = False; zone[y1 + 4:y2 - 4, max(0, x1 - ex):min(Wd, x2 + ex)] = True
            if idx: zone &= clair
        def placer(zone):
            ys, xs = np.where(zone); cx, cy = int(xs.mean()), int(ys.mean()); mots = mots_fr(z['trad'])
            for t in range(46, 13, -1):
                r = bulles.essai(zone, mots, t, cx, cy)
                if r: return t, r
            coupe = [x for w in mots for x in (bulles.couper(w) if len(w) >= 8 else [w])]
            for t in range(30, 10, -1):
                r = bulles.essai(zone, coupe, t, cx, cy)
                if r: return t, r
        zone &= ~autres
        res = placer(zone)
        if res is None or res[0] < 24:   # rectangle élargi jusqu'aux traits verticaux (bords de case / de bulle)
            col = cv2.dilate((g[y1:y2, :] < np.median(g[y1:y2, x1:x2]) - 40).astype(np.uint8), np.ones((1, 9), np.uint8)).mean(0)
            l, r = x1, x2
            while l > max(0, x1 - int(bw * 1.5)) and col[l - 1] < 0.22: l -= 1
            while r < min(Wd, x2 + int(bw * 1.5)) and col[r] < 0.22: r += 1
            z3 = np.zeros((H, Wd), bool); z3[y1 + 4:y2 - 4, l + 10:r - 10] = True; z3 &= ~autres
            r3 = placer(z3) if z3.sum() > 100 else None
            if r3 and (res is None or r3[0] > res[0]): res = r3
        if res is None or res[0] < 22:   # trop petit : colonne d'origine nettement élargie
            z2 = np.zeros((H, Wd), bool); ex = int(bw * 1.6); z2[y1 + 4:y2 - 4, max(0, x1 - ex):min(Wd, x2 + ex)] = True; z2 &= ~autres
            if idx: z2 &= clair
            r2 = placer(z2)
            if r2 and (res is None or r2[0] > res[0]): res = r2
        enc = o[y1:y2, x1:x2, :3].reshape(-1, 3); lum = enc.mean(1); coul = tuple(int(v) for v in np.median(enc[lum <= np.percentile(lum, 8)], 0))
        if not res: print('TROP LONG', f, z['trad']); continue
        t, (lignes, lh) = res; ft = bulles.police(t)
        for txt, c, top in lignes: dr.text((c, top + lh // 2), txt.replace('\u00a0', ' '), font=ft, fill=coul + (255,), anchor='mm')
    out.save(W + 'out/' + f); print(f[38:], 'ok')
