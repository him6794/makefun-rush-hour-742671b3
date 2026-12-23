import os, heapq
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'
def parse(board):
    veh={}  # letter -> (head r,c, length, horizontal)
    for r,row in enumerate(board):
        for c,ch in enumerate(row):
            if ch=='.': continue
            if ch not in veh:
                # find run extent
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
    letters=sorted(veh)  # 'A' first
    info=[veh[ch] for ch in letters]  # (r,c,L,horiz)
    def cells(pos, inf):
        r,c=pos; L,h=inf[2],inf[3]
        if h: return [(r, c+d) for d in range(L)]
        return [(r+d, c) for d in range(L)]
    start=tuple(inf[0]*6+inf[1] for inf in info)
    def is_goal(state):
        r,c=divmod(state[0],6)
        return c+info[0][2]-1==5
    def heuristic(state):
        # distinct vehicles occupying row 2 right of A's rightmost cell
        a_head=state[0]; ar,ac=divmod(a_head,6)
        if ar!=2: return 0
        blocked=set()
        for i,inf in enumerate(info):
            if i==0: continue
            for r,c in cells((state[i]//6, state[i]%6), inf):
                if r==2 and c>ac+info[0][2]-1: blocked.add(i)
        return len(blocked)
    if is_goal(start): return 0
    # A* : priority (f, g, state)
    best={start:0}
    heap=[(heuristic(start), 0, start)]
    while heap:
        f,g,state=heapq.heappop(heap)
        if best.get(state,10**9)<g: continue
        if is_goal(state): return g
        occ={}
        for i,inf in enumerate(info):
            for cell in cells((state[i]//6, state[i]%6), inf): occ[cell]=i
        for i,inf in enumerate(info):
            r,c,L,h=inf
            sr,sc=divmod(state[i],6)
            for d in (-1,1):
                nr,nc=(sr, sc+d) if h else (sr+d, sc)
                if h and not (0<=nc<=6-L): continue
                if not h and not (0<=nr<=6-L): continue
                tgt=(nr,nc+d*L-1) if h else (nr+d*L-1,nc)
                # cell just past the end in direction d must be free
                if d>0:
                    free_cell=(sr, nc+L-1) if h else (nr+L-1, sc)
                else:
                    free_cell=(sr, nc) if h else (nr, sc)
                if free_cell in occ: continue
                ns=list(state); ns[i]=nr*6+nc; ns=tuple(ns)
                if g+1<best.get(ns,10**9):
                    best[ns]=g+1
                    heapq.heappush(heap,(g+1+heuristic(ns), g+1, ns))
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
