# Recherche des FText (historique "Base") et des chaînes japonaises dans les .uexp d'un pak
import sys, re, struct, json, collections
sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from pak import Pak
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
KEY = re.compile(rb'\x21\x00\x00\x00([0-9A-F]{32})\x00')
def rfs(d, i):
    n = struct.unpack_from('<i', d, i)[0]
    if n == 0: return '', i + 4
    if n < 0:
        if -n > 20000: raise ValueError
        return d[i+4:i+4-2*n-2].decode('utf-16le'), i + 4 - 2*n
    if n > 20000: raise ValueError
    return d[i+4:i+4+n-1].decode('utf-8'), i + 4 + n
def ns_before(d, k):
    if d[k-4:k] == b'\0\0\0\0' and d[k-5] == 0: return ''
    for L in range(1, 120):
        s = k - 4 - L
        if s < 5: break
        if struct.unpack_from('<i', d, s)[0] == L and d[k-1] == 0 and d[s-1] == 0:
            try: return d[s+4:k-1].decode('ascii')
            except: return None
    return None
def scan(pakpath, out):
    p = Pak(pakpath); texts = {}; files = collections.Counter(); n = 0
    for name in p.ents:
        if not name.endswith('.uexp') or not name.startswith('GameProject/Content/IND'): continue
        base = name.rsplit('/', 1)[1]; pre = base.split('_')[0]
        if pre in ('T', 'SM', 'SK', 'MI', 'M', 'MF', 'PS', 'NS', 'TX') or p.ents[name][2] > 30 * 2**20: continue
        d = p.get(name); n += 1
        for m in KEY.finditer(d):
            try: src, _ = rfs(d, m.end())
            except Exception: continue
            if not src or not JP.search(src): continue
            ns = ns_before(d, m.start())
            if ns is None: continue
            texts[(ns, m.group(1).decode())] = src; files[name] += 1
    json.dump({'texts': [[k[0], k[1], v] for k, v in texts.items()], 'files': files}, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(n, 'fichiers lus,', len(texts), 'textes,', len(files), 'fichiers avec textes')
if __name__ == '__main__': scan(sys.argv[1], sys.argv[2])
