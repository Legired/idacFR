# Traductions automatiques des textes répétitifs (rangs, grades, codes)
import re, unicodedata
def hw(s): return unicodedata.normalize('NFKC', s)
COUL = [('ブラックダイヤモンド','Diamant noir'),('クリアグリーン','Vert cristal'),('クリアブルー','Bleu cristal'),('クリアレッド','Rouge cristal'),
        ('エメラルド','Émeraude'),('サファイア','Saphir'),('ルビー','Rubis'),('グリーン','Vert'),('ブルー','Bleu'),('レッド','Rouge')]
MODE = {'店内ランク':'Rang Duel en salle','オンラインランク':'Rang en ligne','ストーリーランク':'Rang Histoire','公道最速理論ランク':'Rang Théorie',
        'タイムトライアルランク':'Rang Contre-la-montre'}
def coul(s):
    for a,b in COUL: s = s.replace(a, b + ' ')
    return s.replace(' ★', ' ★').strip()
MODES = {'オンラインバトル':'duel(s) en ligne','店内バトル':'duel(s) en salle','ストーリー':'partie(s) Histoire','タイムトライアル':'contre-la-montre','公道最速理論':'partie(s) Théorie',
         'オンライン':'en ligne'}
def nb(s): return hw(s)
from noms import nom, NOMS
CRS = {'秋名湖':"Lac d'Akina",'妙義':'Myogi','赤城':'Akagi','秋名':'Akina','いろは坂':'Irohazaka','筑波':'Tsukuba','八方ヶ原':'Happogahara','長尾':'Nagao',
       '椿ライン':'Tsubaki Line','碓氷':'Usui','定峰':'Sadamine','土坂':'Tsuchisaka','秋名(雪)':'Akina (neige)','秋名（雪）':'Akina (neige)','箱根':'Hakone',
       'もみじライン':'Momiji Line','もみじ':'Momiji','七曲り':'Nanamagari','群馬サイクルスポーツセンター':'Gunma Cycle Sports Center','群サイ':'Gunsai','小田原':'Odawara'}
RTE = {'下り':'descente','上り':'montée','逆走':'sens inverse','往路':'aller','復路':'retour','左周り':'antihoraire','右周り':'horaire','順走':'sens normal'}
CR = '(' + '|'.join(re.escape(k) for k in sorted(CRS, key=len, reverse=True)) + ')/(' + '|'.join(RTE) + ')'
def crs(c, r): return f'{CRS[c]} {RTE[r]}'
def regle(ja):
    m = re.fullmatch(CR + ' 文太完全制覇', ja)
    if m: return crs(m.group(1), m.group(2)) + ' : Bunta entièrement vaincu'
    m = re.fullmatch(r'([０-９]+)(ｓｔ|ｎｄ|ｒｄ|ｔｈ)Ｔｏｐ([０-９]+)', ja)
    if m: return hw(ja)
    m = re.fullmatch(r'ストーリー([0-9]+)章をクリアした！', ja)
    if m: return f"Chapitre {m.group(1)} de l'histoire terminé !"
    m = re.fullmatch(r'([０-９]+)周目ストーリー([0-9]+)章をクリアした！', ja)
    if m: return f"Chapitre {m.group(2)} de l'histoire terminé ({hw(m.group(1))}e tour) !"
    m = re.fullmatch(r'(秋名|いろは坂|筑波)編\(覚醒\) (Lv\.(\d)撃破|完全制覇)', ja)
    if m: return f"Arc {CRS[m.group(1)]} (éveil) : " + (f'Nv.{m.group(3)} vaincu' if m.group(3) else 'entièrement vaincu')
    m = re.fullmatch(CR + ' 世界(王者|十傑|五十将|百聖|千勇士)', ja)
    if m: return crs(m.group(1), m.group(2)) + ' : ' + {'王者':'champion du monde','十傑':'top 10 mondial','五十将':'top 50 mondial','百聖':'top 100 mondial','千勇士':'top 1000 mondial'}[m.group(3)]
    m = re.fullmatch('Ｍ＋の証【' + CR + '】', ja)
    if m: return 'Preuve de M+ [' + crs(m.group(1), m.group(2)) + ']'
    m = re.fullmatch(r'ＶＳ (.+?)(新鋭|猛者|覇者)', ja)
    if m: return 'VS ' + {'片桐夏向':'Kanata Katagiri','相葉瞬':'Shun Aiba','Ｍ．ベッケンバウアー':'M. Beckenbauer','諸星瀬名':'Sena Morohoshi'}.get(m.group(1), hw(m.group(1))) + ' ' + {'新鋭':'(espoir)','猛者':'(crack)','覇者':'(champion)'}[m.group(2)]
    m = re.fullmatch(r'([Ａ-Ｚａ-ｚ]+)(好き|ファン|愛好者|信者)', ja)
    if m: return {'好き':'Aime les {}','ファン':'Fan de {}','愛好者':'Amateur de {}','信者':'Dévot de {}'}[m.group(2)].format(nom(m.group(1)+'車'))
    m = re.fullmatch(CR + '(世界王者|上位ランカー|ランカー)', ja)
    if m: return {'世界王者':'Champion du monde','上位ランカー':'Top ranker','ランカー':'Ranker'}[m.group(3)] + ' ' + crs(m.group(1), m.group(2))
    m = re.fullmatch(r'([０-９]+)(ｓｔ|ｎｄ|ｒｄ|ｔｈ)(Ｃｈａｍｐｉｏｎ|ＴｏｐＲａｎｋｅｒ|Ｒａｎｋｅｒ)', ja)
    if m: return hw(ja)
    m = re.fullmatch(r'([０-９]+)[週周]目ストーリー([０-９]+)章をクリアした！', ja)
    if m: return f"Chapitre {hw(m.group(2))} de l'histoire terminé ({hw(m.group(1))}e tour) !"
    m = re.fullmatch(r'(アバターパーツ|クルマパーツ)を([0-9０-９]+)種類獲得した！', ja)
    if m: return hw(m.group(2)) + (" pièces d'avatar" if m.group(1)=='アバターパーツ' else ' pièces de voiture') + ' différentes obtenues !'
    m = re.fullmatch(r'(キャッシュ|ラウンドポイント)を累計で([０-９]+)獲得した！', ja)
    if m: return f"{hw(m.group(2))} {'cash' if m.group(1)=='キャッシュ' else 'points de manche'} gagnés au total !"
    m = re.fullmatch(r'([０-９]+)車種(フルチューンした|購入した)！', ja)
    if m: return f"{hw(m.group(1))} voiture(s) {'préparée(s) au maximum' if 'チューン' in m.group(2) else 'achetée(s)'} !"
    m = re.fullmatch(r'(.+)を([０-９]+)回使用した！', ja)
    if m: return f'{nom(m.group(1))} utilisée {hw(m.group(2))} fois !'
    for suf, fr in (('乗り','Pilote de {}'),('使い','Maître de la {}'),('職人','Artisan de la {}'),('マイスター','Meister de la {}'),('同好会会員','Membre du club {}')):
        m = re.fullmatch(r'([Ａ-Ｚ０-９ －]+|[^の]+?)' + suf, ja)
        if m and (re.fullmatch('[Ａ-Ｚ０-９ －]+', m.group(1)) or m.group(1) in NOMS): return fr.format(nom(m.group(1)))
    m = re.fullmatch(r'４人全員が(.+)でレースした！', ja)
    if m: return f'Course à 4 en {nom(m.group(1))} !'
    m = re.fullmatch(r'(.+)属性の車種を([０-９]+)台購入した！', ja)
    if m: return f'{hw(m.group(2))} voitures de type {nom(m.group(1))} achetées !'
    m = re.fullmatch(r'(.+)の付添人', ja)
    if m and m.group(1) in NOMS: return f'Accompagnateur de {nom(m.group(1))}'
    m = re.fullmatch(r'(.+)の相棒', ja)
    if m and m.group(1) in NOMS: return f'Coéquipier de {nom(m.group(1))}'
    m = re.fullmatch(r'(.+)の親睦Lvが([０-９]+)になった！', ja)
    if m and m.group(1) in NOMS: return f'Amitié avec {nom(m.group(1))} : Nv.{hw(m.group(2))} !'
    def ctx(x):
        x = x or ''
        mm = re.fullmatch(CR + 'で', x)
        if mm: return ' sur ' + crs(*mm.groups())
        mm = re.fullmatch(r'(?:シーズン([０-９]+))?ラウンド([０-９]+)ｔｈで', x)
        if mm: return (f' en saison {hw(mm.group(1))}' if mm.group(1) else '') + f' (manche {hw(mm.group(2))})'
        return None
    m = re.fullmatch(r'(.*?)ランキング([０-９]+)位～([０-９]+)位を獲得！', ja)
    if m and ctx(m.group(1)) is not None: return f'{hw(m.group(2))}e à {hw(m.group(3))}e au classement{ctx(m.group(1))} !'
    m = re.fullmatch(r'(.*?)ランキング([０-９]+)位を獲得！', ja)
    if m and ctx(m.group(1)) is not None: return f'{hw(m.group(2))}e au classement{ctx(m.group(1))} !'
    m = re.fullmatch(r'(.*?ｔｈで)([０-９]+)位～([０-９]+)位を獲得！', ja)
    if m and ctx(m.group(1)) is not None: return f'{hw(m.group(2))}e à {hw(m.group(3))}e{ctx(m.group(1))} !'
    m = re.fullmatch(r'(.*?ｔｈで)([０-９]+)位を獲得！', ja)
    if m and ctx(m.group(1)) is not None: return f'{hw(m.group(2))}e{ctx(m.group(1))} !'
    m = re.fullmatch(r'(.*?)ランキングで([０-９]+)位～([０-９]+)位を獲得！', ja)
    if m: return f'{hw(m.group(2))}e à {hw(m.group(3))}e au classement{(" " + nom(m.group(1))) if m.group(1) else ""} !'
    m = re.fullmatch(r'(.*?)ランキングで([０-９]+)位を獲得！', ja)
    if m: return f'{hw(m.group(2))}e au classement{(" " + nom(m.group(1))) if m.group(1) else ""} !'
    m = re.fullmatch(r'(.*?)で?([０-９]+)位～([０-９]+)位を獲得！', ja)
    if m: return f'{hw(m.group(2))}e à {hw(m.group(3))}e{(" en " + nom(m.group(1))) if m.group(1) else ""} !'
    m = re.fullmatch(r'(.*?)で?([０-９]+)位を獲得！', ja)
    if m: return f'{hw(m.group(2))}e{(" en " + nom(m.group(1))) if m.group(1) else ""} !'
    m = re.fullmatch(r'([０-９]+)ｔｈＴｏｐ([０-９]+)', ja)
    if m: return f'{hw(m.group(1))}th Top{hw(m.group(2))}'
    m = re.fullmatch(r'([０-９]+)ｔｈＣｈａｍｐｉｏｎ', ja)
    if m: return f'{hw(m.group(1))}th Champion'
    m = re.fullmatch(CR + 'の文太レベル★(.+)を撃破した！', ja)
    if m: return f'Bunta ★{hw(m.group(3))} battu sur {crs(m.group(1), m.group(2))} !'
    m = re.fullmatch(CR + ' 文太★(.+)撃破', ja)
    if m: return f'{crs(m.group(1), m.group(2))} : Bunta ★{hw(m.group(3))} battu'
    m = re.fullmatch(CR + 'で(PROFESSIONAL|MASTER＋|MASTER|EXPERT)を獲得した！', ja)
    if m: return f'{hw(m.group(3))} obtenu sur {crs(m.group(1), m.group(2))} !'
    m = re.fullmatch(CR + '始めました', ja)
    if m: return f'Débute sur {crs(*m.groups())}'
    m = re.fullmatch(CR + 'の常連', ja)
    if m: return f'Habitué de {crs(*m.groups())}'
    m = re.fullmatch(CR + 'の探求者', ja)
    if m: return f'Explorateur de {crs(*m.groups())}'
    m = re.fullmatch(CR + 'のコース熟練度が([０-９]+)になった！', ja)
    if m: return f'Maîtrise de {crs(m.group(1), m.group(2))} : {hw(m.group(3))} !'
    m = re.fullmatch(r'シーズン([０-９]+)で初めて([Ａ-Ｚ]+)を獲得した！', ja)
    if m: return f'Premier {hw(m.group(2))} de la saison {hw(m.group(1))} !'
    m = re.fullmatch(r'シーズン([０-９]+)で([Ａ-Ｚ]+)を異なる([０-９]+)コース/ルートで獲得した！', ja)
    if m: return f'{hw(m.group(2))} sur {hw(m.group(3))} tracés différents en saison {hw(m.group(1))} !'
    m = re.fullmatch(r'(オンラインバトル|店内バトル|ストーリー|タイムトライアル|公道最速理論)を([０-９]+)回プレイした！', ja)
    if m: return f'{nb(m.group(2))} {MODES[m.group(1)]} joué(s) !'
    m = re.fullmatch(r'(オンラインバトル|店内バトル|タイムトライアル|公道最速理論)で([０-９]+)回勝利した！', ja)
    if m: return f'{nb(m.group(2))} victoire(s) en {MODES[m.group(1)].replace("duel(s) ","duel ").replace("partie(s) ","")} !'
    m = re.fullmatch(r'(オンラインバトル|店内バトル|公道最速理論)で([０-９]+)連勝した！', ja)
    if m: return f'{nb(m.group(2))} victoires d\'affilée en {MODES[m.group(1)].replace("duel(s) ","duel ").replace("partie(s) ","")} !'
    m = re.fullmatch(r'([０-９]+)連勝中の相手に勝利した！', ja)
    if m: return f'Victoire contre un adversaire sur {nb(m.group(1))} victoires d\'affilée !'
    m = re.fullmatch(r'(?:([０-９]+)周目)?ストーリー([０-９]+)章をクリアした！', ja)
    if m: return (f'Chapitre {nb(m.group(2))} de l\'histoire terminé' + (f' ({nb(m.group(1))}e tour)' if m.group(1) else '') + ' !')
    m = re.fullmatch(r'走り屋グレードが(.+)になった！', ja)
    if m: return f'Grade de pilote : {hw(m.group(1))} !'
    m = re.fullmatch(r'(店内ランク|オンラインランク|ストーリーランク|公道最速理論ランク|タイムトライアルランク)が(.+)になった！', ja)
    if m: return f'{MODE[m.group(1)]} : {coul(m.group(2))} !'
    m = re.fullmatch(r'(店内ランク|オンラインランク|ストーリーランク|公道最速理論ランク|タイムトライアルランク)があがった！', ja)
    if m: return f'{MODE[m.group(1)]} en hausse !'
    m = re.fullmatch(r'ＰＲＩＤＥが(.+)に到達した！', ja)
    if m: return f'PRIDE {hw(m.group(1))} atteint !'
    if ja == 'ＰＲＩＤＥに参戦した！': return 'Entrée en PRIDE !'
    m = re.fullmatch(r'[Ａ-Ｚ０-９ー]+', ja)
    if m: return hw(ja)
    m = re.fullmatch(r'([Ａ-Ｚ０-９]+)(トレノ|レビン)(２ドア)?', ja)
    if m: return hw(m.group(1)) + ' ' + {'トレノ':'Trueno','レビン':'Levin'}[m.group(2)] + (' 2 portes' if m.group(3) else '')
    m = re.fullmatch(r'(ブラックダイヤモンド|クリアグリーン|クリアブルー|クリアレッド|エメラルド|サファイア|ルビー|グリーン|ブルー|レッド)(★+)', ja)
    if m: return coul(ja)
    m = re.fullmatch(r'親睦Lv\.(.+)', ja)
    if m: return 'Amitié Nv.' + m.group(1)
    return None
