import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pak import Pak
from tex import info, replace
from PIL import Image
BASE = r'@JEU@\1.50\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak'
def construire(carte, dossier, orig=None):
    p = Pak(BASE); out = {}; bad = []
    for png, chemin in json.load(open(carte, encoding='utf-8')).items():
        f = os.path.join(dossier, png)
        if not os.path.exists(f): continue
        if orig and open(f, 'rb').read() == open(os.path.join(orig, png), 'rb').read(): continue
        ua, ue = chemin + '.uasset', chemin + '.uexp'
        if ue not in p.ents: bad.append((png, 'absent')); continue
        uexp = p.get(ue)
        try:
            img = Image.open(f).convert('RGBA'); t = info(uexp)
            if img.size != (t['sx'], t['sy']): img = img.resize((t['sx'], t['sy']), Image.LANCZOS)
            out[ue] = replace(uexp, img); out[ua] = p.get(ua)
        except Exception as e: bad.append((png, repr(e)[:150]))
    return out, bad
if __name__ == '__main__':
    out, bad = construire(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    print(len(out) // 2, 'textures', len(bad), 'échecs'); [print(b) for b in bad]
