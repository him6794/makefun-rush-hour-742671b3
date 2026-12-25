import os, heapq
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'
def parse(board):
    veh={}
    for r,row in enumerate(board):
        for c,ch in enumerate(row):
            if ch=='.' or ch in veh: continue
            if c+1<6 and row[c+1]==ch:
                L=2
                while c+L<6 and row[c+L]==ch: L+=1
                veh[ch]=(r,c,L,True)
            else:
                L=1
                while r+L<6 and board[r+L][c]==ch: L+=1
                veh[ch]=(r,c,L,False)
    return veh
_MASK_CACHE={}
_MOVE_CACHE={}
# Occupancy masks for every legal placement of a vehicle of length L
# (horizontal when h is true, vertical otherwise): om[pos] is the 36-bit
# mask of the cells it covers, rm[pos] the part of that mask on row 2
# (the exit lane). Both depend only on (L, h), so they are cached and
# shared by every vehicle of that shape and every board in the file.
def _masks_for(L, h):
    key = (L, h)
    hit = _MASK_CACHE.get(key)
    if hit is None:
        om = [0]*36
        rm = [0]*36
        for pos in range(36):
            r, c = divmod(pos, 6)
            if h and c + L > 6:
                continue  # horizontal vehicle would run off the board
            if not h and r + L > 6:
                continue  # vertical vehicle would run off the board
            m = 0
            for d in range(L):
                rr = r + d if not h else r
                cc = c + d if h else c
                m |= 1 << (rr * 6 + cc)
            om[pos] = m
            rm[pos] = m & 0x3F000  # keep only the row-2 cells
        hit = (om, rm)
        _MASK_CACHE[key] = hit
    return hit
def _build_moves(info, occ_masks):
    moves = []
    for _i, (_r0, _c0, L, h) in enumerate(info):
        _key = (L, h, _i)
        _mt = _MOVE_CACHE.get(_key)
        if _mt is None:
            _mt = [()]*36
            for _pos in range(36):
                if not occ_masks[_i][_pos]:
                    continue  # vehicle of this shape cannot sit here
                _r, _c = divmod(_pos, 6)
                _lst = []
                if h:
                    for _nc in (_c - 1, _c + 1):
                        if _nc < 0 or _nc + L > 6:
                            continue
                        _probe = 1 << (_r * 6 + (_nc + L - 1 if _nc > _c else _nc))
                        _lst.append((_r * 6 + _nc, _probe,
                                     occ_masks[_i][_r * 6 + _nc],
                                     (_r * 6 + _nc) << (6 * _i)))
                else:
                    for _nr in (_r - 1, _r + 1):
                        if _nr < 0 or _nr + L > 6:
                            continue
                        _probe = 1 << (((_nr + L - 1 if _nr > _r else _nr) * 6) + _c)
                        _lst.append((_nr * 6 + _c, _probe,
                                     occ_masks[_i][_nr * 6 + _c],
                                     (_nr * 6 + _c) << (6 * _i)))
                if _lst:
                    _mt[_pos] = _lst
            _MOVE_CACHE[_key] = _mt
        moves.append(_mt)
    return moves


def solve(board):
    veh=parse(board)
    letters=sorted(veh)
    info=[veh[ch] for ch in letters]
    occ_masks=[]; row2_masks=[]
    for _r0,_c0,L,h in info:
        _om, _rm = _masks_for(L, h)
        occ_masks.append(_om); row2_masks.append(_rm)
    # Precompute, per vehicle and per board position, the one-step moves:
    # (new position, probe bit of the cell just vacated/entered, new
    # occupancy mask, bit-field part for the packed state). Cached per
    # (length, orientation, vehicle index) across all boards.
    moves = _build_moves(info, occ_masks)
    A_len=info[0][2]
    _REGION={}
    for _ac in range(6):
        _m=0
        for _c in range(_ac+A_len, 6): _m|=1<<(12+_c)
        _REGION[_ac]=_m
    _ROW2=[i for i in range(1,len(info)) if any(row2_masks[i])]
    def heuristic(state):
        ap=state & 63
        if ap//6 != 2: return 0
        region=_REGION[ap % 6]
        if not region: return 0
        cnt=0
        for i in _ROW2:
            if row2_masks[i][(state >> (6*i)) & 63] & region: cnt+=1
        return cnt + (18 - A_len - (ap % 6))
    _exit_pos = 12 + 6 - A_len
    start=0
    for _i,inf in enumerate(info): start |= (inf[0]*6+inf[1]) << (6*_i)
    if (start & 63) == _exit_pos: return 0
    best={start:0}
    _occ=0
    for _i in range(len(info)): _occ|=occ_masks[_i][(start >> (6*_i)) & 63]
    _h0=heuristic(start)
    heap=[(_h0, 0, 0, start, _occ, _h0)]
    _pop=heapq.heappop; _push=heapq.heappush; _get=best.get; _INF=1<<30; _n=len(info); _om=occ_masks; _mv=moves
    _shifts=[6*i for i in range(_n)]; _clr=[~(63 << s) for s in _shifts]
    # Expand A first, then vehicles that can block row 2 (the exit lane),
    # then the rest: exit-relevant moves are tried before irrelevant ones.
    _ORDER=[0]+_ROW2+[i for i in range(1,_n) if i not in _ROW2]
    while heap:
        f,_,g,state,occ,hh=_pop(heap)
        if _get(state,_INF)<g: continue
        if (state & 63) == _exit_pos: return g
        g1=g+1
        for i in _ORDER:
            sh=_shifts[i]; cur=(state >> sh) & 63
            mv_i=_mv[i][cur]; om_i=_om[i][cur]
            for _npos, probe, nmask, setpart in mv_i:
                if occ & probe: continue
                ns=(state & _clr[i]) | setpart
                if g1<_get(ns,_INF):
                    best[ns]=g1
                    _nh=heuristic(ns) if i==0 else hh
                    _push(heap,(g1+_nh, -g1, g1, ns, occ & ~om_i | nmask, _nh))
    return -1
os.makedirs(O,exist_ok=True)
for f in sorted(os.listdir(I)):
    if not f.endswith('.in'): continue
    lines=open(I+'/'+f).read().splitlines()
    T=int(lines[0].split()[0]); out=[]
    for k in range(T):
        board=lines[1+6*k:1+6*k+6]
        out.append(str(solve(board)))
    open(O+'/'+f[:-3]+'.out','w').write('\n'.join(out)+'\n')
