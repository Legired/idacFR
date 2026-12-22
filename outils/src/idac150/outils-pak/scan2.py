# FText "Base" (toutes clés) + tables de textes (StringTable) d'un pak
import sys, re, struct, json, collections
sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from pak import Pak
from scan import rfs, ns_before
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
LET = re.compile('[A-Za-z]{2}')
KEY = re.compile(rb'([\x02-\x80])\x00\x00\x00([\x21-\x7e][\x20-\x7e]*)\x00')
def stringtable(d):
    try:
        ns, i = rfs(d, 12)
        if not ns or not ns.isascii(): return None
        n = struct.unpack_from('<i', d, i)[0]; i += 4
        if not 0 < n < 100000: return None
        out = []
        for _ in range(n):
            k, i = rfs(d, i); v, i = rfs(d, i); out.append((k, v))
        return ns, out
    except Exception: return None
def scan(pakpath, out):
    p = Pak(pakpath); ft = {}; st = {}; files = collections.Counter(); n = 0
    for name in p.ents:
        if not name.endswith('.uexp') or not name.startswith('GameProject/Content/IND'): continue
        base = name.rsplit('/', 1)[1]; pre = base.split('_')[0]
        if pre in ('T', 'SM', 'SK', 'MI', 'M', 'MF', 'PS', 'NS', 'TX') or p.ents[name][2] > 30 * 2**20: continue
        d = p.get(name); n += 1
        t = stringtable(d)
        if t:
            for k, v in t[1]:
                if v.strip(): st[(t[0], k)] = v; files[name] += 1
            continue
        for m in KEY.finditer(d):
            if m.group(1)[0] != len(m.group(2)) + 1: continue
            try: src, _ = rfs(d, m.end())
            except Exception: continue
            if not src or not (JP.search(src) or LET.search(src)): continue
            k = m.start()
            if d[k-5:k] == b'\x01\x00\x00\x00\x00': ns, s = '', k - 6
            else:
                ns = ns_before(d, k)
                if ns is None: continue
                s = k - 4 - (len(ns) + 1 if ns else 0) - 1
            if d[s] != 0 or struct.unpack_from('<I', d, s - 4)[0] > 0xff: continue
            ft[(ns, m.group(2).decode())] = (src, name); files[name] += 1
    json.dump({'ftext': [[k[0], k[1], v[0], v[1]] for k, v in ft.items()], 'st': [[k[0], k[1], v] for k, v in st.items()]},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(n, 'fichiers lus,', len(ft), 'FText,', len(st), 'entrées de tables')
if __name__ == '__main__': scan(sys.argv[1], sys.argv[2])
