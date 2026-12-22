# Lance manga-image-translator avec le traducteur "original" remplacé par une table JSON {japonais: français}.
# Les textes absents de la table sont notés dans manquants.txt et laissés tels quels.
import os, sys, json, runpy
table_path = os.environ['MIT_DICO']
table = json.load(open(table_path, encoding='utf-8')) if os.path.exists(table_path) else {}
manq = os.environ.get('MIT_MANQUANTS')
import re, difflib
_norm = lambda s: re.sub(r'[\s・‥…：:！!？?、。⁉‼＝=]', '', s)
_N = {_norm(k): k for k in table}
def _cherche(q):
    if q in table: return table[q]
    n = _norm(q)
    if n in _N: return table[_N[n]]
    m = difflib.get_close_matches(n, list(_N), 1, 0.8)
    return table[_N[m[0]]] if m else None
from manga_translator.translators import original
_COURANT = {}
import manga_translator.mode.local as _L0
_o0 = _L0.MangaTranslatorLocal._translate_file
async def _tf0(self, path, dest, config, ctx):
    _COURANT['p'] = path
    try:
        import bulles; bulles.CHEMIN = path
    except Exception: pass
    return await _o0(self, path, dest, config, ctx)
_L0.MangaTranslatorLocal._translate_file = _tf0
async def _translate(self, from_lang, to_lang, queries):
    out = []
    for q in queries:
        t = 'x' if os.environ.get('MIT_TOUT') else _cherche(q)   # MIT_TOUT : tout effacer (fonds pour lama_masque)
        if t is None:
            if manq:
                with open(manq, 'a', encoding='utf-8') as f: f.write(os.path.basename(_COURANT.get('p', '')) + '\t' + q + '\n')
            t = ''  # absent du dictionnaire : zone laissée intacte (ni effacée ni réécrite)
        out.append(t)
    return out
original.OriginalTranslator._translate = _translate
if os.environ.get('MIT_BULLES'):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bulles, manga_translator.rendering as _R
    _R.render_textblock_list_eng = lambda img, regions, **kw: bulles.rendu(img, regions, **kw)
if os.environ.get('MIT_REGIONS'):
    # exporte, pour chaque image, les zones de texte détectées (boîte, texte lu, couleurs, taille, sens)
    import manga_translator.mode.local as _L, manga_translator.manga_translator as _M
    _cur = {}
    _o1 = _L.MangaTranslatorLocal._translate_file
    async def _tf(self, path, dest, config, ctx):
        _cur['p'] = path; return await _o1(self, path, dest, config, ctx)
    _L.MangaTranslatorLocal._translate_file = _tf
    _o2 = _M.MangaTranslator._run_text_rendering
    async def _tr(self, config, ctx):
        regs = []
        for r in (ctx.text_regions or []):
            try: fg, bg = r.get_font_colors()
            except Exception: fg, bg = None, None
            regs.append({'xyxy': [int(v) for v in r.xyxy], 'lines': np.array(r.lines).astype(int).tolist(), 'texte': r.text, 'trad': r.translation,
                         'taille': int(r.font_size), 'sens': r.direction, 'fg': None if fg is None else [int(v) for v in fg], 'bg': None if bg is None else [int(v) for v in bg]})
        with open(os.environ['MIT_REGIONS'], 'a', encoding='utf-8') as f:
            f.write(json.dumps({'image': os.path.basename(_cur.get('p', '')), 'zones': regs}, ensure_ascii=False) + '\n')
        return await _o2(self, config, ctx)
    _M.MangaTranslator._run_text_rendering = _tr
    import numpy as np
sys.argv = ['manga_translator'] + sys.argv[1:]
runpy.run_module('manga_translator', run_name='__main__')
