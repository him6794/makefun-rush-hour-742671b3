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
def solve(board):
    veh=parse(board)
    letters=sorted(veh)
    info=[veh[ch] for ch in letters]
    # Precompute per-vehicle occupancy mask (36-bit) and row-2 mask for each legal head position.
    occ_masks=[]; row2_masks=[]
    for r0,c0,L,h in info:
        om=[0]*36; rm=[0]*36
        for pos in range(36):
            r,c=divmod(pos,6)
            if h and c+L>6: continue
            if not h and r+L>6: continue
            m=0
            for d in range(L):
                rr=r+d if not h else r; cc=c+d if h else c
                m|=1<<(rr*6+cc)
            om[pos]=m
            rm[pos]=m & 0x3F000  # row 2 = bits 12..17
        occ_masks.append(om); row2_masks.append(rm)
    # Precomputed legal moves per vehicle per position: (npos, probe_bit, new_occ_mask)
    moves=[]
    for _i,(r0,c0,L,h) in enumerate(info):
        _mt=[()]*36
        for _pos in range(36):
            if not occ_masks[_i][_pos]: continue
            _r,_c=divmod(_pos,6); _lst=[]
            if h:
                for _nc in (_c-1,_c+1):
                    if _nc<0 or _nc+L>6: continue
                    _lst.append((_r*6+_nc, 1<<((_r*6)+(_nc+L-1 if _nc>_c else _nc)), occ_masks[_i][_r*6+_nc]))
            else:
                for _nr in (_r-1,_r+1):
                    if _nr<0 or _nr+L>6: continue
                    _lst.append((_nr*6+_c, 1<<(((_nr+L-1 if _nr>_r else _nr)*6)+_c), occ_masks[_i][_nr*6+_c]))
            if _lst: _mt[_pos]=_lst
        moves.append(_mt)
    A_len=info[0][2]
    def is_goal(state):
        return state[0]%6 + A_len - 1 == 5
    _REGION={}
    for _ac in range(6):
        _m=0
        for _c in range(_ac+A_len, 6): _m|=1<<(12+_c)
        _REGION[_ac]=_m
    _ROW2=[i for i in range(1,len(info)) if any(row2_masks[i])]
    def heuristic(state):
        ar,ac=divmod(state[0],6)
        if ar!=2: return 0
        region=_REGION.get(ac,0)
        if not region: return 0
        cnt=0
        for i in _ROW2:
            if row2_masks[i][state[i]] & region: cnt+=1
        return cnt
    start=tuple(inf[0]*6+inf[1] for inf in info)
    if is_goal(start): return 0
    best={start:0}
    _occ=0
    for _i in range(len(info)): _occ|=occ_masks[_i][start[_i]]
    _h0=heuristic(start)
    heap=[(_h0, 0, 0, start, _occ, _h0)]
    _pop=heapq.heappop; _push=heapq.heappush; _get=best.get; _INF=1<<30; _n=len(info); _om=occ_masks; _mv=moves
    while heap:
        f,_,g,state,occ,hh=_pop(heap)
        if _get(state,_INF)<g: continue
        if is_goal(state): return g
        for i in range(_n):
            for npos, probe, nmask in _mv[i][state[i]]:
                if occ & probe: continue
                ns=state[:i]+(npos,)+state[i+1:]
                if g+1<_get(ns,_INF):
                    best[ns]=g+1
                    _nh=heuristic(ns) if i==0 else hh
                    _push(heap,(g+1+_nh, -(g+1), g+1, ns, occ & ~_om[i][state[i]] | nmask, _nh))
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
