# Textures UE4.24 cuites : lecture (BC1/BC3/BC5/BC7/BGRA8) en image PIL
import struct, re
from PIL import Image
BCN = {'PF_DXT1': 1, 'PF_DXT3': 2, 'PF_DXT5': 3, 'PF_BC4': 4, 'PF_BC5': 5, 'PF_BC7': 7}
def info(uexp):
    m = re.search(rb'PF_[A-Z0-9_]+\0', uexp); i = m.start()
    sx, sy, packed, ln = struct.unpack_from('<iiIi', uexp, i - 16)
    fmt = m.group()[:-1].decode(); j = m.end()
    first, nmips = struct.unpack_from('<ii', uexp, j); j += 8
    cooked, flags, cnt, size, off = struct.unpack_from('<iIiiq', uexp, j); j += 24
    inline = not (flags & 0x01)  # BULKDATA_PayloadAtEndOfFile => dans .ubulk
    return dict(sx=sx, sy=sy, fmt=fmt, nmips=nmips, flags=flags, size=size, off=off, data_at=j if inline else None)
def decode(uexp, ubulk=None):
    t = info(uexp)
    raw = uexp[t['data_at']:t['data_at'] + t['size']] if t['data_at'] is not None else ubulk[t['off']:t['off'] + t['size']]
    if t['fmt'] in BCN: return Image.frombytes('RGBA', (t['sx'], t['sy']), raw, 'bcn', BCN[t['fmt']]), t
    if t['fmt'] == 'PF_B8G8R8A8': return Image.frombytes('RGBA', (t['sx'], t['sy']), raw, 'raw', 'BGRA'), t
    if t['fmt'] == 'PF_G8': return Image.frombytes('L', (t['sx'], t['sy']), raw), t
    raise ValueError(t['fmt'])

import subprocess, tempfile, os
TEXCONV = r'@RACINE@\texconv.exe'
DXGI = {'PF_BC7': 'BC7_UNORM', 'PF_DXT1': 'BC1_UNORM', 'PF_DXT5': 'BC3_UNORM', 'PF_B8G8R8A8': 'B8G8R8A8_UNORM'}
def encode(img, fmt):
    """Image PIL -> données brutes au format du jeu (mip 0 seulement)."""
    d = tempfile.mkdtemp(); src = os.path.join(d, 'i.png'); img.convert('RGBA').save(src)
    subprocess.run([TEXCONV, '-nologo', '-y', '-m', '1', '-f', DXGI[fmt], '-o', d, src], check=True, capture_output=True)
    dds = open(os.path.join(d, 'i.dds'), 'rb').read()
    off = 128 + (20 if dds[84:88] == b'DX10' else 0)
    return dds[off:]
def replace(uexp, img):
    """Remplace l'image (mêmes dimensions et format) dans un .uexp à données intégrées."""
    t = info(uexp); assert t['data_at'] is not None and t['nmips'] == 1, t
    assert img.size == (t['sx'], t['sy']), (img.size, t)
    raw = encode(img, t['fmt']); assert len(raw) == t['size'], (len(raw), t['size'])
    return uexp[:t['data_at']] + raw + uexp[t['data_at'] + t['size']:]
