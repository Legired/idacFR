# Lecture/réécriture des propriétés « taguées » UE4.24 (uexp d'un export) pour changer des FString (StrProperty)
# en mettant à jour la taille de toutes les propriétés englobantes, puis la SerialSize de l'export dans le uasset.
import struct
NATIFS = {'Vector', 'Vector2D', 'Vector4', 'Rotator', 'Quat', 'Color', 'LinearColor', 'Guid', 'IntPoint', 'IntVector', 'Box', 'Box2D',
          'DateTime', 'Timespan', 'SoftObjectPath', 'SoftClassPath', 'FrameNumber', 'GameplayTagContainer', 'GameplayTag',
          'PerPlatformFloat', 'PerPlatformInt'}

def noms(ua):
    """Table des noms du uasset (UE4.24)."""
    i = 4; leg = struct.unpack_from('<i', ua, i)[0]; i += 4
    if leg != -4: i += 4
    i += 8
    n = struct.unpack_from('<i', ua, i)[0]; i += 4 + n * 20
    i += 4
    L = struct.unpack_from('<i', ua, i)[0]; i += 4 + (L if L > 0 else -2 * L)
    i += 4
    cnt, off = struct.unpack_from('<ii', ua, i)
    out = []; j = off
    for _ in range(cnt):
        L = struct.unpack_from('<i', ua, j)[0]; j += 4
        if L >= 0: s = ua[j:j + L - 1].decode('latin1'); j += L
        else: s = ua[j:j - 2 * L - 2].decode('utf-16le'); j += -2 * L
        j += 4; out.append(s)
    return out

def lire_fstring(d, i):
    L = struct.unpack_from('<i', d, i)[0]
    if L == 0: return '', i + 4
    if L > 0: return d[i + 4:i + 3 + L].decode('latin1'), i + 4 + L
    return d[i + 4:i + 4 - 2 * L - 2].decode('utf-16le'), i + 4 - 2 * L

def ecrire_fstring(s):
    if not s: return struct.pack('<i', 0)
    # UE4 n'écrit en ANSI que l'ASCII pur (IsPureAnsi) : tout caractère > 0x7F (é, è…) doit passer en UTF-16
    try: b = s.encode('ascii'); return struct.pack('<i', len(b) + 1) + b + b'\0'
    except UnicodeEncodeError: b = s.encode('utf-16le'); return struct.pack('<i', -(len(b) // 2 + 1)) + b + b'\0\0'

class Lecteur:
    """Parcourt les propriétés ; note la position de chaque champ « taille » et l'étendue qu'il couvre, et chaque FString."""
    def __init__(s, d, N): s.d, s.N, s.tailles, s.chaines, s.echecs = d, N, [], [], 0
    def nom(s, i):
        k, n = struct.unpack_from('<ii', s.d, i)
        return s.N[k] + ('_%d' % (n - 1) if n else ''), i + 8
    def props(s, i):
        while True:
            nm, i = s.nom(i)
            if nm == 'None': return i
            ty, i = s.nom(i); size = struct.unpack_from('<i', s.d, i)[0]; pos_size = i; i += 8
            sn = inner = None
            if ty == 'StructProperty': sn, i = s.nom(i); i += 16
            elif ty in ('ByteProperty', 'EnumProperty', 'SetProperty'): _, i = s.nom(i)
            elif ty == 'ArrayProperty': inner, i = s.nom(i)
            elif ty == 'MapProperty': kt, i = s.nom(i); inner, i = s.nom(i); inner = (kt, inner)
            elif ty == 'BoolProperty': i += 1
            hg = s.d[i]; i += 1
            if hg: i += 16
            debut = i
            # transaction : si la valeur ne se lit pas jusqu'au bout, on oublie tout ce qu'elle a noté
            # (une lecture qui déraille note de fausses tailles et de fausses chaînes avant de lever l'erreur)
            nt, nc = len(s.tailles), len(s.chaines)
            try:
                fin = s.valeur(ty, sn, inner, i, nm, size)
                # contrôle : un conteneur lu doit finir exactement à la fin annoncée par son tag
                if fin is not None and fin != debut + size: raise ValueError('fin %d au lieu de %d' % (fin, debut + size))
            except Exception: s.echecs += 1; del s.tailles[nt:]; del s.chaines[nc:]
            s.tailles.append((pos_size, debut, debut + size))
            i = debut + size
    def valeur(s, ty, sn, inner, i, nm, size):
        """Lit la valeur ; rend la position de fin quand elle est connue (None = non lue, on saute)."""
        if ty == 'StrProperty': s.chaines.append((i, nm)); return lire_fstring(s.d, i)[1]
        if ty == 'StructProperty' and sn not in NATIFS: return s.props(i)
        if ty == 'MapProperty':
            kt, vt = inner; nrem, j = struct.unpack_from('<i', s.d, i)[0], i + 4
            if nrem: return None
            cnt = struct.unpack_from('<i', s.d, j)[0]; j += 4
            if not cnt: return j
            # valeur struct d'une map : le tag ne dit pas quel struct. On essaie en propriétés taguées ;
            # si ça ne tombe pas juste, et que la clé a une taille fixe, c'est un struct natif de taille fixe (FColor…) : on saute.
            nt, nc = len(s.tailles), len(s.chaines); j0 = j
            try:
                for _ in range(cnt):
                    j = s.simple(kt, j, nm, cle=True)
                    j = s.simple(vt, j, nm)
                if j == i + size: return j
                raise ValueError('map')
            except Exception:
                del s.tailles[nt:]; del s.chaines[nc:]
                if vt == 'StructProperty' and kt in s.TAILLES:
                    reste = i + size - j0 - cnt * s.TAILLES[kt]
                    if reste >= 0 and reste % cnt == 0: return None
                raise
        if ty == 'ArrayProperty':
            cnt = struct.unpack_from('<i', s.d, i)[0]; j = i + 4
            if inner == 'StrProperty':
                for _ in range(cnt): s.chaines.append((j, nm)); _, j = lire_fstring(s.d, j)
                return j
            if inner == 'StructProperty':
                _, j = s.nom(j); _, j = s.nom(j); isz = struct.unpack_from('<i', s.d, j)[0]; pos = j; j += 8
                isn, j = s.nom(j); j += 16; hg = s.d[j]; j += 1 + (16 if hg else 0)
                s.tailles.append((pos, j, j + isz))
                if isn in NATIFS: return None
                for _ in range(cnt): j = s.props(j)
                return j
        return None

    TAILLES = {'IntProperty': 4, 'UInt32Property': 4, 'FloatProperty': 4, 'NameProperty': 8, 'EnumProperty': 8, 'ByteProperty': 8,
               'Int64Property': 8, 'BoolProperty': 1, 'ObjectProperty': 4, 'SoftObjectProperty': 12}
    def simple(s, ty, j, nm, cle=False):
        if ty == 'StrProperty':
            if not cle: s.chaines.append((j, nm))
            return lire_fstring(s.d, j)[1]
        if ty == 'StructProperty': return s.props(j)
        if ty in s.TAILLES: return j + s.TAILLES[ty]
        raise ValueError('type de map ' + ty)

def parcourir(d, N, table=True):
    """Propriétés de l'objet, puis (DataTable) les lignes : FName + propriétés."""
    L = Lecteur(d, N); i = L.props(0)
    if table:
        i += 4; n = struct.unpack_from('<i', d, i)[0]; i += 4
        for _ in range(n): _, i = L.nom(i); i = L.props(i)
    return L, i

def remplacer(ua, ue, trad, table=True):
    """trad : {chaîne d'origine: nouvelle chaîne}. Rend (uasset, uexp, nb de remplacements)."""
    N = noms(ua); L, fin = parcourir(ue, N, table)
    chg = []
    for pos, nm in L.chaines:
        s, e = lire_fstring(ue, pos)
        if s in trad and trad[s] != s: chg.append((pos, e, ecrire_fstring(trad[s])))
    if not chg: return ua, ue, 0
    d = bytearray(ue)
    # tailles englobantes : pour chaque champ, somme des deltas des changements situés dans son étendue
    maj = {}
    import bisect
    cs = sorted(chg); cp = [p for p, e, nb in cs]; cum = [0]
    for p, e, nb in cs: cum.append(cum[-1] + len(nb) - (e - p))
    for pos_size, a, b in L.tailles:
        delta = cum[bisect.bisect_left(cp, b)] - cum[bisect.bisect_left(cp, a)]
        if delta: maj[pos_size] = delta
    for ps, dl in maj.items(): struct.pack_into('<i', d, ps, struct.unpack_from('<i', d, ps)[0] + dl)
    for p, e, nb in sorted(chg, reverse=True): d[p:e] = nb
    total = len(d) - len(ue)
    # SerialSize de l'export (= taille du uexp moins le tag final de 4 octets), et BulkDataStartOffset
    ua = bytearray(ua); vieux = len(ue) - 4; n = 0
    for k in range(0, len(ua) - 8):
        if struct.unpack_from('<q', ua, k)[0] == vieux:
            struct.pack_into('<q', ua, k, vieux + total); n += 1
    assert n == 1, ('SerialSize trouvée %d fois' % n)
    vb = len(ua) + len(ue) - 4
    for k in range(0, len(ua) - 8):
        if struct.unpack_from('<q', ua, k)[0] == vb: struct.pack_into('<q', ua, k, vb + total)
    verifier(ue, L, fin, bytes(d), N, table, chg, trad)
    return bytes(ua), bytes(d), len(chg)

def verifier(ue, L, fin, d, N, table, chg, trad):
    """Relit le uexp réécrit : même structure (tailles, chaînes, échecs, fin), chaque taille cohérente, chaque chaîne attendue."""
    L2, fin2 = parcourir(d, N, table)
    pos = sorted(p for p, e, nb in chg); dl = {p: len(nb) - (e - p) for p, e, nb in chg}
    import bisect
    cum = [0]
    for p in pos: cum.append(cum[-1] + dl[p])
    mp = lambda x: x + cum[bisect.bisect_left(pos, x)]
    err = []
    # un conteneur illisible dans l'original (sauté par sa taille, octets inchangés) peut redevenir lisible par hasard après décalage :
    # on exige les mêmes tailles et les mêmes chaînes, et pas plus d'échecs qu'avant
    if L2.echecs > L.echecs or (len(L2.tailles), len(L2.chaines)) != (len(L.tailles), len(L.chaines)):
        err.append('structure %s -> %s' % ((L.echecs, len(L.tailles), len(L.chaines)), (L2.echecs, len(L2.tailles), len(L2.chaines))))
    elif sorted((mp(ps), mp(a), mp(b)) for ps, a, b in L.tailles) != sorted(L2.tailles): err.append('tailles déplacées')
    if mp(fin) != fin2 or len(d) - fin2 != len(ue) - fin: err.append('fin %d/%d' % (fin2, mp(fin)))
    for (p, nm), (p2, nm2) in zip(L.chaines, L2.chaines):
        s = lire_fstring(ue, p)[0]; s2 = lire_fstring(d, p2)[0]
        if s2 != trad.get(s, s): err.append('chaîne %r -> %r' % (s, s2)); break
    # aucun octet hors des chaînes et des champs de taille ne doit changer
    champs = {mp(ps) for ps, a, b in L.tailles}
    a = 0
    for p, e, nb in sorted(chg):
        pn = mp(p)
        seg_o, seg_n = ue[a:p], d[mp(a) if a else 0:pn]
        if len(seg_o) != len(seg_n): err.append('segment'); break
        b0 = mp(a) if a else 0
        for k in ([] if seg_o == seg_n else range(0, len(seg_o))):
            if seg_o[k] != seg_n[k] and not any((b0 + k - j) in champs for j in range(4)):
                err.append('octet modifié hors taille à %d' % (a + k)); break
        a = e
    if err: raise ValueError('réécriture refusée : ' + '; '.join(err[:3]))
