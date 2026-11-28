"""Turns the fragmented MP4 that Chrome's MediaRecorder writes into a standard MP4 (no re-encoding).
Chrome's file has no sample index and a 0 or first-fragment duration, so players show a few seconds and Chrome can't
seek in it. This reads every sample from the fragments (moof/trun), writes one moov with full sample tables
(stts, stss, ctts, stsc, stsz, co64) and the real durations, and puts all sample data in one mdat.
Usage: python -I marketing/fix_mp4.py FILE.mp4 ...   (rewrites each file in place)"""
import struct, sys

CONTAINERS = {'moov', 'trak', 'mdia', 'minf', 'stbl', 'mvex', 'moof', 'traf', 'edts', 'dinf', 'udta'}

def parse(b, off, end):
    """Box tree: list of [type, start, size, header_size, children]."""
    out = []
    while off + 8 <= end:
        size, typ = struct.unpack('>I4s', b[off:off + 8]); hdr = 8
        if size == 1: size = struct.unpack('>Q', b[off + 8:off + 16])[0]; hdr = 16
        if size == 0: size = end - off
        t = typ.decode('latin1')
        out.append([t, off, size, hdr, parse(b, off + hdr, off + size, ) if t in CONTAINERS else []])
        off += size
    return out

def find(boxes, t): return [x for x in boxes if x[0] == t]
def box(t, payload): return struct.pack('>I4s', 8 + len(payload), t.encode('latin1')) + payload
def fullbox(t, v, flags, payload): return box(t, struct.pack('>I', (v << 24) | flags) + payload)

def samples(b, top):
    """Every sample per track id: [size, duration, cto, is_sync, file offset], in decode order."""
    moov = find(top, 'moov')[0]
    trex = {}
    for mv in find(moov[4], 'mvex'):
        for x in find(mv[4], 'trex'):
            tid, _, dur, size, flags = struct.unpack('>IIIII', b[x[1] + 12:x[1] + 32]); trex[tid] = (dur, size, flags)
    out = {}
    for moof in find(top, 'moof'):
        for traf in find(moof[4], 'traf'):
            h = find(traf[4], 'tfhd')[0]; p = h[1] + 8; fl = int.from_bytes(b[p + 1:p + 4], 'big'); tid = struct.unpack('>I', b[p + 4:p + 8])[0]
            dur, size, sflags = trex.get(tid, (0, 0, 0)); base = moof[1]; q = p + 8
            if fl & 0x1: base = struct.unpack('>Q', b[q:q + 8])[0]; q += 8
            if fl & 0x2: q += 4
            if fl & 0x8: dur = struct.unpack('>I', b[q:q + 4])[0]; q += 4
            if fl & 0x10: size = struct.unpack('>I', b[q:q + 4])[0]; q += 4
            if fl & 0x20: sflags = struct.unpack('>I', b[q:q + 4])[0]; q += 4
            for tr in find(traf[4], 'trun'):
                p = tr[1] + 8; v = b[p]; f = int.from_bytes(b[p + 1:p + 4], 'big'); n = struct.unpack('>I', b[p + 4:p + 8])[0]; q = p + 8
                data = base
                if f & 0x1: data = base + struct.unpack('>i', b[q:q + 4])[0]; q += 4
                first = None
                if f & 0x4: first = struct.unpack('>I', b[q:q + 4])[0]; q += 4
                for i in range(n):
                    d, s, sf, c = dur, size, sflags, 0
                    if f & 0x100: d = struct.unpack('>I', b[q:q + 4])[0]; q += 4
                    if f & 0x200: s = struct.unpack('>I', b[q:q + 4])[0]; q += 4
                    if f & 0x400: sf = struct.unpack('>I', b[q:q + 4])[0]; q += 4
                    if f & 0x800: c = struct.unpack('>i' if v else '>I', b[q:q + 4])[0]; q += 4
                    if i == 0 and first is not None: sf = first
                    out.setdefault(tid, []).append([s, d, c, not (sf & 0x10000), data]); data += s
    return out

def stbl(b, old_stbl, smp, video):
    stsd = find(old_stbl[4], 'stsd')[0]; parts = [bytes(b[stsd[1]:stsd[1] + stsd[2]])]
    runs = []                                                   # stts: run-length durations
    for s in smp:
        if runs and runs[-1][1] == s[1]: runs[-1][0] += 1
        else: runs.append([1, s[1]])
    parts.append(fullbox('stts', 0, 0, struct.pack('>I', len(runs)) + b''.join(struct.pack('>II', *r) for r in runs)))
    if video and not all(s[3] for s in smp):
        sync = [i + 1 for i, s in enumerate(smp) if s[3]]
        parts.append(fullbox('stss', 0, 0, struct.pack('>I', len(sync)) + b''.join(struct.pack('>I', i) for i in sync)))
    if any(s[2] for s in smp):
        cr = []
        for s in smp:
            if cr and cr[-1][1] == s[2]: cr[-1][0] += 1
            else: cr.append([1, s[2]])
        parts.append(fullbox('ctts', 1, 0, struct.pack('>I', len(cr)) + b''.join(struct.pack('>Ii', *r) for r in cr)))
    parts.append(fullbox('stsc', 0, 0, struct.pack('>IIII', 1, 1, 1, 1)))   # one sample per chunk
    parts.append(fullbox('stsz', 0, 0, struct.pack('>II', 0, len(smp)) + b''.join(struct.pack('>I', s[0]) for s in smp)))
    parts.append(fullbox('co64', 0, 0, struct.pack('>I', len(smp)) + b''.join(struct.pack('>Q', s[5]) for s in smp)))
    return box('stbl', b''.join(parts))

def rebuild(b, x, smp_by_track, tid_of, mv_ts, durs, chunk_shift):
    """Copies box x, replacing mvex (dropped), stbl (rebuilt) and the duration fields."""
    t, o, size, hdr, kids = x
    if t == 'mvex': return b''
    if t == 'trak':
        tid = tid_of[o]
        return box('trak', b''.join(rebuild(b, k, smp_by_track, {**tid_of, 'cur': tid}, mv_ts, durs, chunk_shift) for k in kids))
    if t == 'stbl':
        tid = tid_of['cur']; return stbl(b, x, smp_by_track[tid], tid_of.get(('video', tid), False))
    if t in ('mvhd', 'tkhd', 'mdhd'):
        raw = bytearray(b[o:o + size]); v = raw[8]
        if t == 'mvhd': d, at = round(max(durs.values()) * mv_ts), (32 if v else 24)
        elif t == 'tkhd': d, at = round(durs[tid_of['cur']] * mv_ts), (36 if v else 28)
        else: d, at = round(durs[tid_of['cur']] * tid_of[('ts', tid_of['cur'])]), (32 if v else 24)
        struct.pack_into('>Q' if v else '>I', raw, at, d); return bytes(raw)
    if kids: return box(t, b''.join(rebuild(b, k, smp_by_track, tid_of, mv_ts, durs, chunk_shift) for k in kids))
    return bytes(b[o:o + size])

def fix(path):
    b = open(path, 'rb').read(); top = parse(b, 0, len(b))
    if not find(top, 'moof'): return None, None                 # already a standard MP4
    smp = samples(b, top); moov = find(top, 'moov')[0]
    mv = find(moov[4], 'mvhd')[0]; mv_ts = struct.unpack('>I', b[mv[1] + (28 if b[mv[1] + 8] else 20):][:4])[0]
    tid_of, durs = {}, {}
    for trak in find(moov[4], 'trak'):
        tk = find(trak[4], 'tkhd')[0]; v = b[tk[1] + 8]; tid = struct.unpack('>I', b[tk[1] + (28 if v else 20):][:4])[0]; tid_of[trak[1]] = tid
        mdia = find(trak[4], 'mdia')[0]; md = find(mdia[4], 'mdhd')[0]; v = b[md[1] + 8]
        ts = struct.unpack('>I', b[md[1] + (28 if v else 20):][:4])[0]; tid_of[('ts', tid)] = ts
        hd = find(mdia[4], 'hdlr')[0]; tid_of[('video', tid)] = b[hd[1] + 16:hd[1] + 20] == b'vide'
        durs[tid] = sum(s[1] for s in smp[tid]) / ts
    # New layout: ftyp, moov, mdat. Sample data is copied in decode order, interleaved by original file position.
    order = sorted((s[4], tid, i) for tid in smp for i, s in enumerate(smp[tid]))
    ftyp = bytes(b[find(top, 'ftyp')[0][1]:][:find(top, 'ftyp')[0][2]])
    for _, tid, i in order: smp[tid][i].append(0)                  # placeholder for the new offset
    moov_len = len(rebuild(b, moov, smp, tid_of, mv_ts, durs, 0)); data_start = len(ftyp) + moov_len + 16
    pos = data_start; chunks = []
    for off, tid, i in order:
        s = smp[tid][i]; s[5] = pos; chunks.append(b[off:off + s[0]]); pos += s[0]
    moov_new = rebuild(b, moov, smp, tid_of, mv_ts, durs, 0); assert len(moov_new) == moov_len
    mdat = struct.pack('>I4sQ', 1, b'mdat', 16 + (pos - data_start))   # 64-bit size header (16 bytes)
    open(path, 'wb').write(ftyp + moov_new + mdat + b''.join(chunks))
    return {tid: round(d, 2) for tid, d in durs.items()}, round(max(durs.values()), 2)

if __name__ == '__main__':
    for f in sys.argv[1:]: print(f, 'tracks (s):', *fix(f))
