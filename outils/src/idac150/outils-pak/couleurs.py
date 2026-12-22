# Noms de couleurs des voitures (FString des DataTables) : noms officiels en lettres latines, noms génériques en français.
import re, json, sys
MOTS = {  # katakana -> anglais (noms officiels)
 'スコーティア':'Scotia','サテライト':'Satellite','ピレネー':'Pyrenees','カナル':'Canal','パッション':'Passion','ムーンライト':'Moonlight',
 'アイスグレー':'Ice Grey','アイセル':'Icel','アイゼン':'Eisen','アクティブ':'Active','アゲート':'Agate','アスリート':'Athlete','アメジスト':'Amethyst',
 'アルティメットメタル':'Ultimate Metal','アークティック':'Arctic','イエロイッシュ':'Yellowish','インディアン':'Indian','インディ':'Indy',
 'インパクト':'Impact','ウイニング':'Winning','ウォーム':'Warm','エボリューション':'Evolution','エモーショナル':'Emotional','カイザー':'Kaiser',
 'カーニバル':'Carnival','カーマイン':'Carmine','ガン':'Gun','ガーズ':'Guards','キャプティバ':'Captiva','キャララ':'Carrara','ギャラクシー':'Galaxy',
 'クイーンズ':"Queen's",'クラシック':'Classic','クランベリー':'Cranberry','クリスタル':'Crystal','クール':'Cool','グラナダ':'Granada',
 'グラファイト':'Graphite','グランプリ':'Grand Prix','グリニッシュ':'Greenish','コルドバ':'Cordoba','コンペディション':'Competition','サターン':'Saturn',
 'サテン':'Satin','サンセット':'Sunset','サンライズ':'Sunrise','サンライト':'Sunlight','シャスト':'Chaste','シャドー':'Shadow','シャーロット':'Charlotte',
 'シルバーストーン':'Silverstone','ジェット':'Jet','スターライト':'Starlight','スターリング':'Sterling','スティール':'Steel','ストロング':'Strong',
 'ストーミー':'Stormy','スパーク':'Spark','スパークリング':'Sparkling','スピーディー':'Speedy','スピード':'Speed','スーパークリア':'Super Clear',
 'スーパー':'Super','セブリング':'Sebring','ソニック':'Sonic','ダイヤモンド':'Diamond','ダンデライオン':'Dandelion','ダーククラシック':'Dark Classic',
 'ダークブラウニッシュ':'Dark Brownish','チャンピオンシップ':'Championship','チャンピオン':'Champion','ディープ':'Deep','ティール':'Teal',
 'トワイライト':'Twilight','ナイト':'Night','ニュートロン':'Neutron','ニューフォーミュラ':'New Formula','ネオ':'Neo','ハイライト':'Highlight',
 'ハーバー':'Harbor','バイブラント':'Vibrant','バーニング':'Burning','パルマー':'Palmer','パープリッシュ':'Purplish','ピュア':'Pure','ピューター':'Pewter',
 'ファントム':'Phantom','フォーミュラ':'Formula','フレイム':'Flame','フレンチ':'French','フロスト':'Frost','ブリリアント':'Brilliant',
 'ブルーイッシュ':'Bluish','アージェンタム':'Argentum','ブレイズ':'Blaze','プラチナ':'Platinum','プレシャス':'Precious','プレミアム':'Premium',
 'プロミネンス':'Prominence','ベイサイド':'Bayside','ベルベット':'Velvet','ベルリナ':'Berlina','ベロシティ':'Velocity','ボーグ':'Vogue','ポーラー':'Polar',
 'マイアミ':'Miami','マットストーム':'Matte Storm','マリタイム':'Maritime','マリナー':'Mariner','ミッドナイト':'Midnight','ミラノ':'Milano',
 'ミレニアム':'Millennium','メテオフレーク':'Meteor Flake','モナコ':'Monaco','モンテカルロ':'Monte Carlo','モンテゴ':'Montego','モンテレー':'Monterey',
 'ライトニング':'Lightning','ラバ':'Lava','レーシング':'Racing','ロジウム':'Rhodium','ロングビーチ':'Long Beach','ローズ':'Rose','ヴィンテージ':'Vintage',
 'アストラル':'Astral','アーバン':'Urban','アールヴァン':'Arlvan','イノセント':'Innocent','オーロラフレア':'Aurora Flare','グレース':'Grace',
 'コスミック':'Cosmic','コーラル':'Coral','コールドライラック':'Cold Lilac','サンバ':'Samba','サンバースト':'Sunburst','シェイド':'Shade',
 'シャンパン':'Champagne','シリカブレス':'Silica Breath','スポーツ':'Sports','ソリッド':'Solid','チタニウム':'Titanium','バーガンディ':'Burgundy',
 'ニューイモラ':'New Imola','ダークネス':'Darkness','プラズマ':'Plasma','ブリティッシュ':'British','ベージュ':'Beige','ムーンロック':'Moonrock',
 'メタリックマゼンダ':'Metallic Magenta','ライム':'Lime','ラグナ':'Laguna','ラディアントエボニー':'Radiant Ebony','リフレッシュ':'Refresh',
 'ロイヤルネイビー':'Royal Navy','サーモテクト':'Thermotect','シアン':'Cyan','ボルドー':'Bordeaux','エレクトリック':'Electric',
 'アイスドチョコレート':'Iced Chocolate','サンシャイン':'Sunshine','ターコイズ':'Turquoise','シェリー':'Sherry','アメジスト':'Amethyst','ピーチ':'Peach',
 'マゼンダベリー':'Magenta Berry','レモンスカッシュ':'Lemon Squash','ガンメタル':'Gunmetal','ジェイド':'Jade',
 'ホワイト':'White','ブラック':'Black','シルバー':'Silver','レッド':'Red','ブルー':'Blue','イエロー':'Yellow','グリーン':'Green','オレンジ':'Orange',
 'グレー':'Grey','グレイ':'Grey','パープル':'Purple','ピンク':'Pink','ゴールド':'Gold','ブラウン':'Brown','アイボリー':'Ivory','マルーン':'Maroon',
 'ワイン':'Wine','ライト':'Light','ダーク':'Dark','パール':'Pearl','メタリック':'Metallic','マイカ':'Mica','シリカ':'Silica','ツートン':'Two-Tone',
 'イエロー':'Yellow','ネイビー':'Navy','クローム':'Chrome','マット':'Matte','メッキ':'Plated','アイス':'Ice','ルーフ':'Roof','トーン':'Tone',
 'スパークル':'Sparkle','ブライト':'Bright','レモン':'Lemon','ハイテック':'High-Tech','ハイフラッシュ':'High-Flash','ハイメタル':'High-Metal','ストーン':'Stone','フラッシュ':'Flash',
}
# Noms entièrement génériques -> français
GEN = {'Lemon Yellow':'Jaune citron','White':'Blanc','Black':'Noir','Silver':'Argent','Red':'Rouge','Blue':'Bleu','Yellow':'Jaune','Green':'Vert','Orange':'Orange','Grey':'Gris',
       'Purple':'Violet','Pink':'Rose','Gold':'Or','Brown':'Marron','Ivory':'Ivoire','Wine Red':'Bordeaux','Coral':'Corail','Beige':'Beige'}
ADJ = {'Light':'clair','Dark':'foncé','Metallic':'métallisé','Pearl':'nacré','Deep':'profond','Mica':'mica'}
FIXE = {'ハイテックツートン':'Bicolore High-tech','ハイフラッシュツートン':'Bicolore High-flash','ハイメタルツートン':'Bicolore High-metal',
        'ウォームホワイトツートン':'Bicolore Warm White','ライムグリーンツートン':'Bicolore Lime Green','ブルーイッシュシルバーツートン':'Bicolore Bluish Silver',
        'EX ミッドナイトパープルⅡ':'EX Midnight Purple II','エモーショナルレッドⅡ':'Emotional Red II','スーパーホワイトⅡ':'Super White II',
        'スーパーレッドⅡ':'Super Red II','スーパーレッドⅣ':'Super Red IV','WRブルー・パール':'WR Blue Pearl','WRブルー・マイカ':'WR Blue Mica',
        'GTシルバーメタリック':'GT Silver Metallic','EX ワインレッド':'EX Bordeaux','DX クローム・メッキ':'DX Chrome miroir'}
def decoupe(s):
    out = []; i = 0
    while i < len(s):
        if s[i] in '・ ': i += 1; continue
        for L in range(min(14, len(s) - i), 0, -1):
            if s[i:i + L] in MOTS: out.append(MOTS[s[i:i + L]]); i += L; break
        else: return None
    return out
def generique(mots):
    """['Light','Green','Metallic'] -> 'Vert clair métallisé' si tout est générique."""
    base = [m for m in mots if m not in ADJ]; adj = [ADJ[m] for m in mots if m in ADJ]
    b = ' '.join(base)
    if b not in GEN: return None
    fr = GEN[b]; fem = fr in ('Rose',)
    return ' '.join([fr] + adj)
def traduire(s, dx):
    if s in FIXE: return FIXE[s]
    if s in dx: return dx[s]
    sep = '\\n' if '\\n' in s else '\n'; lignes = s.split(sep); res = []
    for l in lignes:
        pre = ''
        m = re.match(r'^(EX|DX) ?', l)
        if m: pre = m.group(1) + ' '; l = l[m.end():]
        if l == 'ブラック2トーンルーフ': res.append('Toit noir'); continue
        mots = decoupe(l)
        if mots is None: return None
        g = generique(mots)
        res.append(pre + (g if g else ' '.join(mots)))
    return sep.join(res)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    F = json.load(open('fstrings-jp.json', encoding='utf-8')); cols = sorted(set(s for nm, s, v in F if nm == 'ColorName'))
    dx = {r['ja']: r['fr'] for r in json.load(open('messages-150.json', encoding='utf-8')) if r['ns'] == 'CarDXColorName'}
    T = {}; manque = []
    for c in cols:
        t = traduire(c, dx)
        if t: T[c] = t
        else: manque.append(c)
    json.dump(T, open('couleurs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(T), 'manquent', manque)
    for c in cols:
        if c in T and not c.startswith('DX'): print(c.replace('\n', '/'), '=>', T[c].replace('\n', '/'))
