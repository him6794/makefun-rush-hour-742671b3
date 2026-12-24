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
        om={}; rm={}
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
    A_len=info[0][2]
    def is_goal(state):
        return state[0]%6 + A_len - 1 == 5
    _REGION={}
    for _ac in range(6):
        _m=0
        for _c in range(_ac+A_len, 6): _m|=1<<(12+_c)
        _REGION[_ac]=_m
    _ROW2=[i for i in range(1,len(info)) if any(row2_masks[i].values())]
    def heuristic(state):
        ar,ac=divmod(state[0],6)
        if ar!=2: return 0
        region=_REGION.get(ac,0)
        if not region: return 0
        cnt=0
        for i in _ROW2:
            if row2_masks[i].get(state[i],0) & region: cnt+=1
        return cnt
    start=tuple(inf[0]*6+inf[1] for inf in info)
    if is_goal(start): return 0
    best={start:0}
    _occ=0
    for _i in range(len(info)): _occ|=occ_masks[_i][start[_i]]
    heap=[(heuristic(start), 0, 0, start, _occ)]
    while heap:
        f,_,g,state,occ=heapq.heappop(heap)
        if best.get(state,10**9)<g: continue
        if is_goal(state): return g
        for i,inf in enumerate(info):
            r0,c0,L,h=inf
            sr,sc=divmod(state[i],6)
            if h:
                for nc in (sc-1, sc+1):
                    if nc<0 or nc+L>6: continue
                    # only the cell just past the far end must be free
                    probe=1<<((sr*6)+(nc+L-1 if nc>sc else nc))
                    if occ & probe: continue
                    ns=list(state); ns[i]=sr*6+nc; ns=tuple(ns)
                    if g+1<best.get(ns,10**9):
                        best[ns]=g+1
                        heapq.heappush(heap,(g+1+heuristic(ns), -(g+1), g+1, ns, occ & ~occ_masks[i][state[i]] | occ_masks[i][ns[i]]))
            else:
                for nr in (sr-1, sr+1):
                    if nr<0 or nr+L>6: continue
                    probe=1<<(((nr+L-1 if nr>sr else nr)*6)+sc)
                    if occ & probe: continue
                    ns=list(state); ns[i]=nr*6+sc; ns=tuple(ns)
                    if g+1<best.get(ns,10**9):
                        best[ns]=g+1
                        heapq.heappush(heap,(g+1+heuristic(ns), -(g+1), g+1, ns, occ & ~occ_masks[i][state[i]] | occ_masks[i][ns[i]]))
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
