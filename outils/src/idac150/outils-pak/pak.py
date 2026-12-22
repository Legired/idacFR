# Lecture des .pak UE4.24 (version 8, non chiffrés) et des .locres v2
import struct, io, zlib, os, glob
def _fs(b):
    n = struct.unpack('<i', b.read(4))[0]
    return b.read(-n*2)[:-2].decode('utf-16le') if n < 0 else b.read(n)[:-1].decode('utf-8', 'replace')
class Pak:
    def __init__(s, path):
        s.f = open(path, 'rb'); sz = os.path.getsize(path); s.f.seek(sz - 300); t = s.f.read()
        i = t.rfind(struct.pack('<I', 0x5A6F12E1)); s.encidx = t[i-1]
        ver, off, size = struct.unpack('<IQQ', t[i+4:i+24]); s.ents = {}
        if s.encidx: return
        s.f.seek(off); b = io.BytesIO(s.f.read(size)); s.mount = _fs(b)
        for _ in range(struct.unpack('<i', b.read(4))[0]):
            name = _fs(b); o, sz_, usz, cm = struct.unpack('<qqqI', b.read(28)); b.read(20); blocks = []
            if cm: blocks = [struct.unpack('<qq', b.read(16)) for _ in range(struct.unpack('<I', b.read(4))[0])]
            fl = b.read(1)[0]; b.read(4); s.ents[name] = (o, sz_, usz, cm, blocks, fl)
    def get(s, n):
        o, sz, usz, cm, blocks, fl = s.ents[n]
        if not cm:
            hdr = 8*3 + 4 + 20 + 1 + 4; s.f.seek(o + hdr); return s.f.read(sz)
        out = b''
        for a, e in blocks: s.f.seek(o + a); out += zlib.decompress(s.f.read(e - a))
        return out
def locres(d):
    b = io.BytesIO(d); b.read(16); ver = b.read(1)[0]
    so = struct.unpack('<q', b.read(8))[0]; b.read(4); pos = b.tell(); b.seek(so); strs = []
    for _ in range(struct.unpack('<i', b.read(4))[0]): strs.append(_fs(b)); b.read(4)
    b.seek(pos); res = {}
    for _ in range(struct.unpack('<I', b.read(4))[0]):
        b.read(4); ns = _fs(b)
        for _ in range(struct.unpack('<I', b.read(4))[0]):
            b.read(4); k = _fs(b); b.read(4); res[(ns, k)] = strs[struct.unpack('<i', b.read(4))[0]]
    return res

# ---- écriture ----
import hashlib
def _wfs(s):
    try:
        b = s.encode('ascii') + b'\0'; return struct.pack('<i', len(b)) + b
    except UnicodeEncodeError:
        b = s.encode('utf-16le') + b'\0\0'; return struct.pack('<i', -(len(b)//2)) + b
def locres_rewrite(orig, newtext):
    """Réécrit un .locres v2 : mêmes clés et hachages, textes remplacés par newtext[(ns,key)]."""
    b = io.BytesIO(orig); magic = b.read(16); ver = b.read(1)[0]; assert ver == 2
    so = struct.unpack('<q', b.read(8))[0]; ecount = struct.unpack('<I', b.read(4))[0]
    strs = []; index = {}; body = b''
    nns = struct.unpack('<I', b.read(4))[0]; body += struct.pack('<I', nns)
    for _ in range(nns):
        nsh = b.read(4); ns = _fs(b); nk = struct.unpack('<I', b.read(4))[0]
        body += nsh + _wfs(ns) + struct.pack('<I', nk)
        for _ in range(nk):
            kh = b.read(4); k = _fs(b); sh = b.read(4); i = struct.unpack('<i', b.read(4))[0]
            t = newtext[(ns, k)]
            if t not in index: index[t] = len(strs); strs.append(t)
            body += kh + _wfs(k) + sh + struct.pack('<i', index[t])
    head_len = 16 + 1 + 8 + 4
    tail = struct.pack('<i', len(strs)) + b''.join(_wfs(s) + struct.pack('<i', 1) for s in strs)
    return magic + bytes([ver]) + struct.pack('<q', head_len + len(body)) + struct.pack('<I', ecount) + body + tail
def write_pak(path, files, mount='../../../'):
    """files : {chemin dans le pak: données}. Pak v8 non compressé, non chiffré."""
    def entry(off, d):
        return struct.pack('<qqqI', off, len(d), len(d), 0) + hashlib.sha1(d).digest() + b'\0' + struct.pack('<I', 0)
    out = open(path, 'wb'); idx = _wfs(mount) + struct.pack('<i', len(files))
    for n, d in files.items():
        off = out.tell(); out.write(entry(0, d)); out.write(d); idx += _wfs(n) + entry(off, d)
    io_ = out.tell(); out.write(idx)
    out.write(b'\0'*16 + b'\0' + struct.pack('<IIqq', 0x5A6F12E1, 8, io_, len(idx)) + hashlib.sha1(idx).digest()
              + b'Zlib'.ljust(32, b'\0') + b'\0'*32*4)
    out.close()

def locres_build(entries):
    """Fabrique un .locres v2 : entries = {(namespace, clé): (texte source, traduction)}."""
    import zlib
    crc = lambda s: zlib.crc32(s.encode('utf-32le'))
    byns = {}
    for (ns, k), v in entries.items(): byns.setdefault(ns, []).append((k, v))
    strs, refs, index, body = [], [], {}, struct.pack('<I', len(byns))
    for ns, items in byns.items():
        body += struct.pack('<I', crc(ns)) + _wfs(ns) + struct.pack('<I', len(items))
        for k, (src, t) in items:
            if t not in index: index[t] = len(strs); strs.append(t); refs.append(0)
            refs[index[t]] += 1
            body += struct.pack('<I', crc(k)) + _wfs(k) + struct.pack('<I', crc(src)) + struct.pack('<i', index[t])
    magic = bytes.fromhex('0e147475674a03fc4a15909dc3377f1b')
    tail = struct.pack('<i', len(strs)) + b''.join(_wfs(s) + struct.pack('<i', r) for s, r in zip(strs, refs))
    return magic + b'\x02' + struct.pack('<q', 29 + len(body)) + struct.pack('<I', len(entries)) + body + tail
