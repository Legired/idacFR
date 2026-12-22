"""Chaîne de traduction d'Initial D THE ARCADE, dans n'importe quelle langue (voir TUTO.md).

  python idac_trad.py textes    --pak JEU.pak --projet DOSSIER          sort les textes -> a-traduire.json
  python idac_trad.py couleurs  --pak JEU.pak --projet DOSSIER          sort les noms de couleurs -> couleurs.json
  python idac_trad.py images    --pak JEU.pak --projet DOSSIER          sort les images -> images/originales/*.png
  python idac_trad.py extraire  --pak JEU.pak --projet DOSSIER --filtre .ufont   sort des fichiers bruts (polices…)
  python idac_trad.py construire --pak JEU.pak --projet DOSSIER --texconv texconv.exe   fabrique traduction_99_P.pak
  python idac_trad.py verifier  --pak JEU.pak --projet DOSSIER          relit le pak fabriqué

Le pak du jeu est seulement lu, jamais modifié. Paks non chiffrés uniquement (1.50, 1.70, 2.10)."""
import argparse, collections, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, 'src', 'idac150', 'outils-pak'))
from pak import Pak, locres, locres_build, write_pak
from scan import KEY as CLE_HEX, JP, rfs, ns_before
from scan2 import KEY as CLE, LET, stringtable
import tex
from uprops import noms as noms_uasset, parcourir, lire_fstring, remplacer

LOCRES = 'GameProject/Content/Localization/Game/%s/Game.locres'
IMAGES = ('GameProject/Content/IND/UI/', 'GameProject/Content/IND/StoryDrama/Texture/')
SANS_TEXTE = ('T', 'SM', 'SK', 'MI', 'M', 'MF', 'PS', 'NS', 'TX')   # textures, modèles, matériaux, effets
BALISE = re.compile(r'\{[^}]*\}|<[^>]*>')
CTRL = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')


def ouvrir(chemin):
    p = Pak(chemin)
    if p.encidx: sys.exit('%s : index chiffré, ce script ne sait pas le lire (voir TUTO.md, « Versions 2.31 et suivantes »).' % chemin)
    return p


def lire_json(f, defaut=None):
    if defaut is not None and not os.path.exists(f): return defaut
    return json.load(open(f, encoding='utf-8'))


def ecrire_json(o, f):
    json.dump(o, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


# ---- textes ----
def _chaine(d, i, u16):
    if u16:
        j = i
        while d[j:j + 2] != b'\0\0':
            j += 2
            if j - i > 40000 or j >= len(d): raise ValueError
        return d[i:j].decode('utf-16le'), j + 2
    j = d.index(b'\0', i); return d[i:j].decode('latin1'), j + 1


def textes_fichier(nom, d):
    """Rend [(namespace, clé, texte source, sorte)] pour un .uexp."""
    t = stringtable(d)
    if t: return [(t[0], k, v, 'table') for k, v in t[1] if v.strip()]
    out = []
    for m in CLE_HEX.finditer(d):   # FText à clé automatique (32 chiffres hexadécimaux)
        try: src, _ = rfs(d, m.end())
        except Exception: continue
        ns = ns_before(d, m.start()) if src and JP.search(src) else None
        if ns is not None: out.append((ns, m.group(1).decode(), src, 'ftext'))
    for m in CLE.finditer(d):       # FText à clé quelconque
        if m.group(1)[0] != len(m.group(2)) + 1: continue
        try: src, _ = rfs(d, m.end())
        except Exception: continue
        if not src or not (JP.search(src) or LET.search(src)): continue
        k = m.start()
        if d[k - 5:k] == b'\x01\x00\x00\x00\x00': ns, s = '', k - 6
        else:
            ns = ns_before(d, k)
            if ns is None: continue
            s = k - 4 - (len(ns) + 1 if ns else 0) - 1
        if s < 4 or d[s] != 0 or int.from_bytes(d[s - 4:s], 'little') > 0xff: continue
        out.append((ns, m.group(2).decode(), src, 'ftext'))
    if '/UI/' in nom or 'Blueprint' in nom:   # textes constants du bytecode des Blueprints (EX_TextConst)
        i = d.find(b'\x29\x01')
        while i >= 0:
            try:
                k = i + 2; v = []
                for _ in range(3):   # texte, clé, namespace
                    if d[k] not in (0x1f, 0x34): break
                    s, k = _chaine(d, k + 1, d[k] == 0x34); v.append(s)
                if len(v) == 3: out.append((v[2], v[1], v[0], 'bytecode'))
            except Exception: pass
            i = d.find(b'\x29\x01', i + 1)
    return [r for r in out if not CTRL.search(r[2])]


def _lot_textes(a):
    pak, noms = a; p = Pak(pak); out = []
    for n in noms: out += textes_fichier(n, p.get(n))
    return out


def cmd_textes(a):
    p = ouvrir(a.pak)
    noms = [n for n in p.ents if n.endswith('.uexp') and n.startswith('GameProject/Content/IND') and a.filtre in n
            and n.rsplit('/', 1)[1].split('_')[0] not in SANS_TEXTE and p.ents[n][2] <= 30 * 2**20]
    noms.sort(key=lambda n: p.ents[n][0])
    E = {(ns, k): (v, 'locres') for (ns, k), v in locres(p.get(LOCRES % 'ja')).items()}
    lots = [(a.pak, noms[i:i + 200]) for i in range(0, len(noms), 200)]
    ordre = {'table': 0, 'ftext': 1, 'bytecode': 2}
    with ProcessPoolExecutor(a.processus) as ex: trouves = [r for l in ex.map(_lot_textes, lots) for r in l]
    for ns, k, v, sorte in sorted(trouves, key=lambda r: ordre[r[3]]): E.setdefault((ns, k), (v, sorte))
    ecrire_json([[ns, k, v, s] for (ns, k), (v, s) in E.items()], os.path.join(a.projet, 'entrees.json'))
    f = os.path.join(a.projet, 'a-traduire.json'); T = lire_json(f, {}); avant = len(T)
    for v, s in E.values():
        if JP.search(v): T.setdefault(v, '')
    ecrire_json(T, f)
    print(len(noms), 'fichiers lus ;', len(E), 'entrées', dict(collections.Counter(s for _, s in E.values())))
    print('a-traduire.json :', len(T), 'textes différents, dont', len(T) - avant, 'nouveaux et', sum(1 for v in T.values() if v), 'déjà traduits')


# ---- noms de couleurs des voitures (FString des tables, pas des FText) ----
def tables_couleurs(p):
    return [n for n in p.ents if n.startswith('GameProject/Content/IND/DataTable/') and n.endswith('.uexp') and ('olor' in n or 'DA_CarAsset' in n)]


def cmd_couleurs(a):
    p = ouvrir(a.pak); f = os.path.join(a.projet, 'couleurs.json'); T = lire_json(f, {}); rates = 0; L = [n for n in tables_couleurs(p) if a.filtre in n]
    for n in L:
        d = p.get(n)
        try: lu, _ = parcourir(d, noms_uasset(p.get(n[:-5] + '.uasset')), 'DA_' not in n)
        except Exception: rates += 1; continue
        for pos, _ in lu.chaines:
            s = lire_fstring(d, pos)[0]
            if JP.search(s): T.setdefault(s, '')
    ecrire_json(T, f); print(len(L), 'tables ;', rates, 'illisibles ;', len(T), 'chaînes différentes dans couleurs.json')


# ---- images ----
def _lot_images(a):
    pak, noms, dossier = a; p = Pak(pak); carte = {}; ratees = []
    for n in noms:
        d = p.get(n)
        if b'PF_' not in d: continue
        b = n[:-5]
        try: img, t = tex.decode(d, p.get(b + '.ubulk') if b + '.ubulk' in p.ents else None)
        except Exception as e: ratees.append((n, repr(e)[:80])); continue
        png = b[len('GameProject/Content/'):].replace('/', '__') + '.png'
        img.save(os.path.join(dossier, png)); carte[png] = b
    return carte, ratees


def cmd_images(a):
    p = ouvrir(a.pak); d = os.path.join(a.projet, 'images', 'originales'); os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(a.projet, 'images', 'traduites'), exist_ok=True)
    noms = sorted((n for n in p.ents if n.endswith('.uexp') and n.startswith(IMAGES) and a.filtre in n), key=lambda n: p.ents[n][0])
    f = os.path.join(a.projet, 'images', 'carte.json'); C = lire_json(f, {}); ratees = []
    with ProcessPoolExecutor(a.processus) as ex:
        for c, r in ex.map(_lot_images, [(a.pak, noms[i:i + 100], d) for i in range(0, len(noms), 100)]): C.update(c); ratees += r
    ecrire_json(C, f); print(len(C), 'images dans la carte ;', len(ratees), 'non décodées')
    for r in ratees[:10]: print('  ', *r)


def cmd_extraire(a):
    if not a.filtre: sys.exit('--filtre est obligatoire ici (ex. --filtre .ufont)')
    p = ouvrir(a.pak); d = os.path.join(a.projet, 'fichiers'); os.makedirs(d, exist_ok=True)
    for n in p.ents:
        if a.filtre in n: open(os.path.join(d, n.rsplit('/', 1)[1]), 'wb').write(p.get(n)); print(n)


# ---- construction ----
def cmd_construire(a):
    p = ouvrir(a.pak); T = lire_json(os.path.join(a.projet, 'a-traduire.json')); E = {}; refus = []; faits = 0
    for ns, k, v, sorte in lire_json(os.path.join(a.projet, 'entrees.json')):
        t = T.get(ns + '|' + k) or T.get(v)   # « namespace|clé » : traduction propre à un seul endroit
        if t and sorted(BALISE.findall(v)) != sorted(BALISE.findall(t)): refus.append((v, t)); t = None
        if t: E[(ns, k)] = (v, t); faits += 1
        elif sorte == 'locres': E[(ns, k)] = (v, v)   # pas traduit : le texte du jeu reste
    print('textes traduits', faits, '; balises {…} ou <…> différentes, laissés en japonais :', len(refus))
    for r in refus[:20]: print('  ', *map(repr, r))
    l = locres_build(E); F = {LOCRES % 'ja': l, LOCRES % 'en': l}
    K = {k: v for k, v in lire_json(os.path.join(a.projet, 'couleurs.json'), {}).items() if v}; nc = 0
    for m in tables_couleurs(p) if K else []:
        try: ua, ue, c = remplacer(p.get(m[:-5] + '.uasset'), p.get(m), K, 'DA_' not in m)
        except Exception as e: print('   table de couleurs laissée telle quelle :', m.rsplit('/', 1)[1], repr(e)[:100]); continue
        if c: F[m[:-5] + '.uasset'] = ua; F[m] = ue; nc += c
    if K: print('noms de couleurs remplacés', nc)
    D = os.path.join(a.projet, 'images', 'traduites'); C = lire_json(os.path.join(a.projet, 'images', 'carte.json'), {}); n = 0
    L = sorted(f for f in os.listdir(D) if f.endswith('.png')) if os.path.isdir(D) else []
    if L:
        if not a.texconv: sys.exit('il y a des images à encoder : donne --texconv chemin/vers/texconv.exe')
        tex.TEXCONV = os.path.abspath(a.texconv); from PIL import Image
    for f in L:
        if f not in C: print('   image inconnue de carte.json :', f); continue
        ue = p.get(C[f] + '.uexp')
        try:
            i = tex.info(ue); img = Image.open(os.path.join(D, f)).convert('RGBA')
            if img.size != (i['sx'], i['sy']): print('   redimensionnée :', f, img.size, '->', (i['sx'], i['sy'])); img = img.resize((i['sx'], i['sy']), Image.LANCZOS)
            F[C[f] + '.uexp'] = tex.replace(ue, img); F[C[f] + '.uasset'] = p.get(C[f] + '.uasset'); n += 1
        except Exception as e: print('   image refusée :', f, repr(e)[:150])
    print('images', n, 'sur', len(L)); s = os.path.join(a.projet, 'traduction_99_P.pak'); write_pak(s, F)
    print('écrit :', s, os.path.getsize(s), 'octets')


def cmd_verifier(a):
    p = ouvrir(a.pak); q = ouvrir(os.path.join(a.projet, 'traduction_99_P.pak')); err = 0
    R = locres(q.get(LOCRES % 'ja')); O = locres(p.get(LOCRES % 'ja'))
    manque = [k for k in O if k not in R]; err += len(manque)
    print('textes', len(R), '; clés du jeu absentes', len(manque))
    I = [n for n in q.ents if n.endswith('.uexp') and n.startswith(IMAGES)]
    for n in I:
        try:
            i, j = tex.info(p.get(n)), tex.decode(q.get(n))[1]
            if [i[k] for k in ('sx', 'sy', 'fmt', 'size')] != [j[k] for k in ('sx', 'sy', 'fmt', 'size')]: raise ValueError('format différent')
        except Exception as e: err += 1; print('  ', n, e)
    print(len(I), 'images relues ;', 'tout est bon' if not err else '%d erreurs' % err)
    sys.exit(bool(err))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('commande', choices=['textes', 'couleurs', 'images', 'extraire', 'construire', 'verifier'])
    q.add_argument('--pak', required=True, help='GameProject-WindowsNoEditor.pak de ta copie du jeu')
    q.add_argument('--projet', required=True, help='dossier de travail')
    q.add_argument('--filtre', default='', help='ne traite que les fichiers dont le chemin contient ce texte')
    q.add_argument('--texconv', help='chemin de texconv.exe')
    q.add_argument('--processus', type=int, default=4, help='nombre de processus (4 par défaut)')
    a = q.parse_args(); os.makedirs(a.projet, exist_ok=True); globals()['cmd_' + a.commande](a)
