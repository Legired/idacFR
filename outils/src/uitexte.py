# Méthode mixte pour les images d'interface :
#  1. l'IA (Qwen) efface le texte -> image "efface" (fond reconstruit) ;
#  2. on repère les lignes de texte d'origine en comparant original et effacé ;
#  3. on estime la couleur du texte et de son contour sur l'original ;
#  4. on écrit nous-mêmes le texte français (orthographe garantie) avec une police du jeu,
#     contour, lueur, italique, dégradé ; seul l'endroit du texte est modifié, le reste reste identique au pixel près.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

UFONT = '@RACINE@/idac150/outils-pak/ufont/'
POLICES = {
    'gothique': UFONT + 'FOT-NewRodinProN-EB.ufont',
    'gothique_b': UFONT + 'SEGA_NewRodinN_v2_B.ufont',
    'kaku': UFONT + 'SEGA_KakuGothicDB.ufont',
    'mincho': UFONT + 'SEGA_MatisseN-EB.ufont',
    'serif_gi': 'C:/Windows/Fonts/georgiaz.ttf',
    'serif_g': 'C:/Windows/Fonts/georgiab.ttf',
}

def charger(orig_path, efface_path):
    o = Image.open(orig_path).convert('RGBA')
    e = Image.open(efface_path).convert('RGB').resize(o.size, Image.LANCZOS)
    return o, e

def masque_texte(o, e, seuil=70):
    a = np.array(o)[..., :3].astype(int); b = np.array(e).astype(int)
    d = np.abs(a - b).max(-1)
    # le texte a des bords nets dans l'original ; un simple changement de lueur ou de dégradé n'en a pas
    g = cv2.cvtColor(np.array(o)[..., :3], cv2.COLOR_RGB2GRAY)
    bords = cv2.dilate(cv2.Canny(g, 60, 160), np.ones((5, 5), np.uint8)) > 0
    m = ((d > seuil) & bords & (np.array(o)[..., 3] > 0)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return m

def lignes(m, min_px=20):
    """Regroupe le masque en lignes de texte (boîtes x0,y0,x1,y1)."""
    h = max(3, m.shape[1] // 25)
    k = cv2.dilate(m, np.ones((3, h), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(k)
    bx = [tuple(st[i][:4]) for i in range(1, n) if st[i][4] >= min_px]
    bx = [(x, y, x + w, y + h_) for x, y, w, h_ in bx]
    return sorted(bx, key=lambda b: (b[1], b[0]))

def couleurs(o, e, m, box):
    """Couleur de remplissage (cœur des lettres) et de contour (bord des lettres) sur l'original."""
    x0, y0, x1, y1 = box
    a = np.array(o)[y0:y1, x0:x1, :3]; mm = m[y0:y1, x0:x1]
    coeur = cv2.erode(mm, np.ones((3, 3), np.uint8)).astype(bool)
    bord = mm.astype(bool) & ~coeur
    fill = np.median(a[coeur], 0) if coeur.sum() > 10 else np.median(a[mm.astype(bool)], 0)
    out = np.median(a[bord], 0) if bord.sum() > 10 else None
    if out is not None and np.abs(out - fill).max() < 60: out = None
    return tuple(int(v) for v in fill), (tuple(int(v) for v in out) if out is not None else None)

def calque_texte(txt, police, taille, fill, contour=None, ep=0, lueur=None, rayon=0, italique=0.0, degrade=None):
    f = ImageFont.truetype(POLICES.get(police, police), taille)
    l, t, r, b = f.getbbox(txt, stroke_width=ep)
    W, H = r - l + 4 * (ep + rayon) + int(abs(italique) * (b - t)) + 8, b - t + 4 * (ep + rayon) + 8
    ox, oy = 2 * (ep + rayon) + 4 - l, 2 * (ep + rayon) + 4 - t
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if lueur and rayon:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).text((ox, oy), txt, font=f, fill=lueur + (255,), stroke_width=ep + rayon // 2, stroke_fill=lueur + (255,))
        c.alpha_composite(g.filter(ImageFilter.GaussianBlur(rayon)))
    if contour and ep:
        ImageDraw.Draw(c).text((ox, oy), txt, font=f, fill=contour + (255,), stroke_width=ep, stroke_fill=contour + (255,))
    lettres = Image.new('L', (W, H), 0); ImageDraw.Draw(lettres).text((ox, oy), txt, font=f, fill=255)
    if degrade:
        haut, bas = degrade; g = np.zeros((H, W, 4), np.uint8)
        y0, y1 = oy + t, oy + b
        for y in range(H):
            k = min(1, max(0, (y - y0) / max(1, y1 - y0))); g[y, :, :3] = [int(haut[i] * (1 - k) + bas[i] * k) for i in range(3)]
        g[..., 3] = 255; coul = Image.fromarray(g)
    else:
        coul = Image.new('RGBA', (W, H), fill + (255,))
    c.paste(coul, (0, 0), lettres)
    if italique:
        c = c.transform((W, H), Image.AFFINE, (1, italique, -italique * H / 2, 0, 1, 0), Image.BICUBIC)
    return c.crop(c.getbbox())

def ajuster(box_w, box_h, txt, police, ep, **kw):
    """Plus grande taille dont le texte tient dans la boîte."""
    for t in range(max(8, int(box_h * 1.6)), 6, -1):
        c = calque_texte(txt, police, t, (0, 0, 0), (0, 0, 0) if ep else None, ep, italique=kw.get('italique', 0))
        if c.width <= box_w and c.height <= box_h * 1.25: return t
    return 7

def composer(o, e, m, items, marge=3):
    """items : [{box, txt, police, fill?, contour?, ep, lueur?, rayon, italique, degrade?, align}] -> image finale RGBA."""
    out = o.copy()
    zone = cv2.dilate(m, np.ones((2 * marge + 1, 2 * marge + 1), np.uint8))
    zone = Image.fromarray(zone * 255).filter(ImageFilter.GaussianBlur(1.5))
    fond = Image.composite(e.convert('RGBA'), o, zone)
    fond.putalpha(o.getchannel('A'))
    out = fond
    for it in items:
        x0, y0, x1, y1 = it['box']
        bw, bh = it.get('largeur', x1 - x0), y1 - y0
        t = it.get('taille') or ajuster(bw, bh, it['txt'], it['police'], it.get('ep', 0), italique=it.get('italique', 0))
        c = calque_texte(it['txt'], it['police'], t, it['fill'], it.get('contour'), it.get('ep', 0), it.get('lueur'), it.get('rayon', 0), it.get('italique', 0), it.get('degrade'))
        al = it.get('align', 'centre')
        x = x0 if al == 'gauche' else (x1 - c.width if al == 'droite' else (x0 + x1 - c.width) // 2)
        y = (y0 + y1 - c.height) // 2
        calque = Image.new('RGBA', out.size, (0, 0, 0, 0)); calque.alpha_composite(c, (max(0, x), max(0, y)))
        a = out.getchannel('A'); out.alpha_composite(calque); out.putalpha(ImageChops.lighter(a, calque.getchannel('A')))
    return out

def effacer_local(o, mask, rayon=5):
    """Efface le texte en reconstruisant couleurs ET transparence à partir des pixels voisins (fonds simples, dégradés)."""
    a = np.array(o); m = (mask > 0).astype(np.uint8) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m, rayon, cv2.INPAINT_TELEA)
    al = cv2.inpaint(np.ascontiguousarray(a[..., 3]), m, rayon, cv2.INPAINT_TELEA)
    a[..., :3] = rgb; a[..., 3] = al
    return Image.fromarray(a)
