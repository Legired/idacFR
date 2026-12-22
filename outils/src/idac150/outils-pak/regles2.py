import re
from regles import regle, hw
COUL={'レッド':'rouge','オレンジ':'orange','イエロー':'jaune','ライトグリーン':'vert clair','グリーン':'vert','ライトブルー':'bleu clair','ブルー':'bleu','パープル':'violet','ピンク':'rose','ゴールド':'or','シルバー':'argent','ホワイト':'blanc','ブラック':'noir'}
NEON={'ウェーブ':'Vague','スパーク':'Étincelle','リーフ':'Feuille','ショック':'Choc','サイバー':'Cyber','スノウ':'Neige','シェイプ':'Forme','ストレート':'Droite','スポットライト':'Projecteur'}
RANG={'ルビー':'Rubis','ブラックダイヤモンド':'Diamant noir'}
def regle2(ja):
    m=re.fullmatch(r'(\w+?)(?:（(\w+)）)?',ja)
    if m and m.group(1) in NEON and (m.group(2) is None or m.group(2) in COUL):
        return NEON[m.group(1)]+(f' ({COUL[m.group(2)]})' if m.group(2) else '')
    m=re.fullmatch(r'(店内|ストーリー)ランクが(ルビー|ブラックダイヤモンド)(★+)になった！',ja)
    if m: return f"Rang {'en salle' if m.group(1)=='店内' else 'histoire'} : {RANG[m.group(2)]} {m.group(3)} !"
    m=re.fullmatch(r'走り屋グレードがＸＸＸ([０-９])になった！',ja)
    if m: return f'Grade de pilote : XXX{hw(m.group(1))} !'
    return regle(ja)
DESC={'超高回転型のレース用エンジンに\r\n載せ換えて、パワーUP！':'Moteur de course hauts régimes,\r\nplus de puissance !',
'ターボを装着し、パワーUP！':'Ajout d\'un turbo, plus de puissance !',
'スーパーチャージャーを装着し、\r\nパワーUP！':'Ajout d\'un compresseur,\r\nplus de puissance !',
'パーツ毎の重量バランスを調整、\r\n回転が円滑化しパワーUP！':'Équilibrage des pièces mobiles,\r\nmoteur plus fluide et plus puissant !',
'タービンの口径を大きくし、\r\n大幅にパワーUP！':'Turbo plus gros,\r\nbeaucoup plus de puissance !',
'純正をハイフロー化したタービンを装着し、\r\nバランス良くパワーUP！':'Turbo d\'origine à débit augmenté,\r\npuissance équilibrée !',
'ピックアップ重視の小径タービンを装着し、\r\nレスポンスUP！':'Petit turbo axé sur la réponse,\r\nmeilleure réactivité !',
'アブレイダブルシールを採用したタービンを\r\n装着することで効率を上げ、パワーUP':'Turbo à joint abradable,\r\nmeilleur rendement, plus de puissance',
'ターボラグが無くなり、加速が鋭くなります！':'Plus de temps de réponse turbo, accélérations plus vives !',
'タービンを交換した後にピークパワーをあえて下げ、\r\n過渡特性とバランスを向上！':'Pic de puissance réduit exprès après le turbo,\r\nmeilleure réponse et équilibre !',
'純正のシーケンシャルツインターボを\r\nハイフロー化して再組立てし、パワーUP！':'Biturbo séquentiel d\'origine à débit augmenté\r\net remonté, plus de puissance !',
'V型12気筒の大排気量NAエンジンへ載せ替え、\r\n大幅にパワーUP！':'Moteur V12 atmosphérique grosse cylindrée,\r\nbeaucoup plus de puissance !',
'エンジンを載せ替え、機械式キャブレターターボを\r\n2基装着し大幅にパワーUP！':'Nouveau moteur avec deux turbos à carburateurs,\r\nbeaucoup plus de puissance !',
'タービンの口径を大きくし、エンジン各部を\r\nリファインすることで大幅にパワーUP！':'Turbo plus gros et moteur affiné,\r\nbeaucoup plus de puissance !',
'タービンの口径を大きくし、エンジンを\r\nフルOHして大幅にパワーUP！':'Turbo plus gros et moteur refait,\r\nbeaucoup plus de puissance !',
'レスポンスを重視してセッティング！':'Réglage axé sur la réponse !',
'バランスを重視してセッティング！':'Réglage axé sur l\'équilibre !',
'パワーを重視してセッティング！':'Réglage axé sur la puissance !',
'NAの３ローターエンジンに載せ替え、\r\n大幅にパワーUP！':'Moteur atmosphérique 3 rotors,\r\nbeaucoup plus de puissance !',
'レースのノウハウを投入し、\r\nエンジンを組み直すことでパワーUP！':'Savoir-faire de course,\r\nmoteur remonté pour plus de puissance !',
'さらにボア＋ストロークアップにより排気量を拡大し、\r\nトルク重視でパワーUP！':'Alésage et course augmentés,\r\nplus de couple et de puissance !'}
LAY={'高速':'Vitesse','テクニカル':'Technique','低速':'Lent'}
RTE={'下り':'descente','上り':'montée','左周り/右周り』、『往路/復路':'horaire/antihoraire », « aller/retour'}
def desc(ja):
    m=re.fullmatch(r'(.*?)\r\n『(高速|テクニカル|低速)』レイアウト\r\n『(.+?)』ルート\r\nに適した(チューニング|セッティング)(！?)',ja,re.S)
    if m and m.group(1) in DESC and m.group(3) in RTE:
        return DESC[m.group(1)]+f"\r\nPour les tracés « {LAY[m.group(2)]} »\r\net les sens « {RTE[m.group(3)]} »{' !' if m.group(5) else ''}"
    return DESC.get(ja)
_r2=regle2
def regle2(ja): return _r2(ja) or desc(ja)
MAT={'木':'bois','プレート':'plaque','黒プレート':'plaque noire'}
OBJ={'房':'Pompon','タイヤ':'Pneu','もみじ':'Feuille d\'érable','カセットテープ':'Cassette','ターボ':'Turbo','ロータリー':'Rotatif'}
COUL2=dict(COUL,**{'ブラック':'noir','アクア':'aqua','ブロンズ':'bronze'})
_r3=regle2
def regle2(ja):
    r=_r3(ja)
    if r: return r
    m=re.fullmatch(r'(.+?)（(木|プレート|黒プレート)）',ja)
    if m:
        c=m.group(1)
        mm=re.fullmatch(r'(.+?)（雪）',c)
        base=(CRS2.get(mm.group(1),None)+' (neige)') if mm and mm.group(1) in CRS2 else CRS2.get(c)
        if base: return f'{base} ({MAT[m.group(2)]})'
    m=re.fullmatch(r'(.+?)（(\w+)）',ja)
    if m and m.group(1) in OBJ and m.group(2) in COUL2: return f'{OBJ[m.group(1)]} ({COUL2[m.group(2)]})'
    return None
from regles import CRS as CRS2
