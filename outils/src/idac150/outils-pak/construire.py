import json,re,sys
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0,'.')
from connu import charger, regle2
from pak import locres_build, write_pak
tr=charger(); cor=json.load(open('corrections.json',encoding='utf-8'))
# textes constants du bytecode des Blueprints (14/12 soir), jamais extraits avant : traductions dédiées
for k,v in json.load(open('traductions-bytecode.json',encoding='utf-8')).items(): tr.setdefault(k,v)
def t(src):
    v=cor.get(src) or tr.get(src) or regle2(src)
    return v.replace('\\r','\r').replace('\\n','\n') if v else None
TAG=re.compile(r'\{[^}]*\}|<[^>]*>')
E={}; bad=[]
def add(ns,k,src,fr):
    if ns+'|'+k in cor: fr=cor[ns+'|'+k].replace('\\r','\r').replace('\\n','\n')   # correction propre à une clé (place limitée à un seul endroit)
    if fr is None: return
    if sorted(TAG.findall(src))!=sorted(TAG.findall(fr)): bad.append((src,fr)); return
    E[(ns,k)]=(src,fr)
for r in json.load(open('messages-150.json',encoding='utf-8')): add(r['ns'],r['key'],r['ja'],cor.get(r['ja'],r['fr']).replace('\\r','\r').replace('\\n','\n'))
for ns,k,src in json.load(open('ftext-150.json',encoding='utf-8'))['texts']: add(ns,k,src,t(src))
D=json.load(open('ftext3-150.json',encoding='utf-8'))
for ns,k,src,f in D['ftext']:
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',src): add(ns,k,src,t(src))
# textes constants du bytecode (EX_TextConst) : ex. « バトル / ローリングスタート » du choix d'histoire
for ns,k,src,f in json.load(open('ftext4-bytecode-150.json',encoding='utf-8')):
    if (ns,k) not in E and not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',src): add(ns,k,src,t(src))
MAXL=38
def couper(fr):
    """Répartit le texte en lignes équilibrées de MAXL caractères au plus, sans couper les mots."""
    mots=fr.replace('\r\n',' ').replace('\n',' ').split()
    tot=len(' '.join(mots))
    if tot<=MAXL: return ' '.join(mots)
    import math
    for n in range(math.ceil(tot/MAXL), 6):
        cible=tot/n; L=[]; cur=''
        for w in mots:
            if cur and (len(cur)+1+len(w)>MAXL or (len(L)<n-1 and len(cur)+1+len(w)/2>cible)): L.append(cur); cur=w
            else: cur=(cur+' '+w).strip()
        L.append(cur)
        if len(L)<=n and all(len(x)<=MAXL for x in L): return '\r\n'.join(L)
    return '\r\n'.join(L)
COUPE=('story_RT',)
for ns,k,src in D['st']:
    fr=t(src)
    if fr and ns.startswith(COUPE): fr=couper(fr)
    add(ns,k,src,fr)
print('entrées',len(E),'balises refusées',len(bad))
for b in bad[:10]: print(repr(b))
loc=locres_build(E)
F={'GameProject/Content/Localization/Game/ja/Game.locres':loc,'GameProject/Content/Localization/Game/en/Game.locres':loc}
# noms de couleurs des voitures : FString des tables (pas des FText), réécrites avec mise à jour des tailles (uprops.py)
from pak import Pak as _Pak
from uprops import remplacer as _remplacer
from textures import BASE as _BASE
_p=_Pak(_BASE); _T=json.load(open('couleurs.json',encoding='utf-8')); _nc=0
for _n in [n for n in _p.ents if n.startswith('GameProject/Content/IND/DataTable/') and n.endswith('.uexp') and ('olor' in n or 'DA_CarAsset' in n)]:
    try: _ua,_ue,_k=_remplacer(_p.get(_n[:-5]+'.uasset'),_p.get(_n),_T,'DA_' not in _n)
    except ValueError as _e: print('COULEURS: fichier laissé d''origine', _n.split('/')[-1], str(_e)[:120]); continue
    if _k: F[_n[:-5]+'.uasset']=_ua; F[_n]=_ue; _nc+=_k
print('noms de couleurs remplacés',_nc)
if '--images' in sys.argv:
    from textures import construire as tex_construire
    T,bad=tex_construire('@RACINE@/idac150/comic/carte.json','@RACINE@/idac150/comic/final','@RACINE@/idac150/comic/in')
    print('textures manga',len(T)//2,'échecs',len(bad)); F.update(T)
    T,bad=tex_construire('@RACINE@/idac150/ui/carte-valide.json','@RACINE@/idac150/ui/valide','@RACINE@/idac150/ui/in')
    print('textures interface',len(T)//2,'échecs',len(bad)); [print(b) for b in bad]; F.update(T)
write_pak('IDAC-FR-150_99_P.pak',F)
