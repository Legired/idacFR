# Retouche du 14/12 : tampon MF Ghost « Over !! » en noir, liseré blanc puis rouge.
# À lancer depuis ui/ après la génération de chat_tampons (stamps.py).
import numpy as np, cv2
from PIL import Image
import familles as F
f = 'Common__ChatStamp__Texture__T_ChatStamp_0451.png'
o = F.lire_in(f); mk = np.zeros(o.shape[:2], np.uint8)
zz = o[190:292, 105:425, :3].astype(int); sat = zz.max(-1) - zz.min(-1)
mk[190:292, 105:425] = ((zz.mean(-1) < 150) | (sat > 30)).astype(np.uint8)
poly = np.zeros_like(mk); cv2.fillPoly(poly, [np.array([(105, 227), (425, 191), (425, 262), (105, 292)], np.int32)], 1)
mk = cv2.dilate(mk & poly, np.ones((7, 7), np.uint8)) & cv2.dilate(poly, np.ones((5, 5), np.uint8))
al = o[..., 3].copy(); F.lama_ia(o, mk); o[..., 3] = al
for _ in range(2):
    r = o[..., :3].astype(int); rouge = ((r[..., 0] > r[..., 1] + 22) & (poly > 0)).astype(np.uint8)
    rouge = cv2.dilate(rouge, np.ones((5, 5), np.uint8)) & poly
    o[..., :3] = cv2.inpaint(np.ascontiguousarray(o[..., :3]), rouge, 9, cv2.INPAINT_TELEA)
img = Image.fromarray(o)
c = F.texte_couches('Over !!', 'gothique', 90, [((205, 0, 0), 14), ((255, 255, 255), 9)], [(0, (10, 10, 10)), (1, (30, 30, 30))], 0.12)
c = c.crop(c.getbbox()); k = min(300 / c.width, 78 / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS).rotate(4, Image.BICUBIC, expand=True)
img.alpha_composite(c, (258 - c.width // 2, 244 - c.height // 2))
img.save('familles/chat_tampons/' + f)
