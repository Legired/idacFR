# Lit l'index d'un .pak UE4 (v8, non chiffré) avec le SHA1 de chaque fichier ; sortie JSON {nom: [taille, sha1]}
import struct, io, os, sys, json
sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from pak import _fs
def index(path):
    f = open(path, 'rb'); sz = os.path.getsize(path); f.seek(sz - 300); t = f.read()
    i = t.rfind(struct.pack('<I', 0x5A6F12E1)); enc = t[i - 1]
    ver, off, size = struct.unpack('<IQQ', t[i + 4:i + 24])
    if enc: raise SystemExit('index chiffré')
    f.seek(off); b = io.BytesIO(f.read(size)); mount = _fs(b); out = {}
    for _ in range(struct.unpack('<i', b.read(4))[0]):
        name = _fs(b); o, sz_, usz, cm = struct.unpack('<qqqI', b.read(28)); h = b.read(20).hex()
        if cm: [b.read(16) for _ in range(struct.unpack('<I', b.read(4))[0])]
        b.read(5); out[name] = [usz, h]
    return ver, mount, out
if __name__ == '__main__':
    ver, mount, d = index(sys.argv[1]); print(ver, mount, len(d))
    json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'))
