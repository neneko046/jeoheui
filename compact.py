#!/usr/bin/env python3
# coding: utf-8
"""Compact 9x9 Aheui normalization with explicit guard cells."""
from __future__ import annotations
import argparse
import itertools
import re
import sys

from compact9_data import HEIGHT, WIDTH, LEFT_GUARD, TEMPLATES, GUARDS, STATE_START, STATE_EXIT

VOWELS = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
MOVES = dict(zip("아야어여오요우유차처초추", ((0,1),(0,2),(0,-1),(0,-2),(-1,0),(-2,0),(1,0),(2,0),(0,1),(0,-1),(-1,0),(1,0))))
OPS = frozenset("차처초추")
ROUTES = frozenset("아야어여오요우유")
REVERSE = {"D":"U","U":"D","R":"L","L":"R"}
TRANSPOSE = dict(zip("아야어여오요우유ㅇ", "우유오요어여아야ㅇ"))
NOP_PATTERN = (("nop_ignored", "nop_ignored_v", "nop_ignored"),
               ("nop_ignored_h", "nop", "nop_ignored_h"),
               ("nop_ignored", "nop_ignored_v", "nop_ignored"))

VOWEL_CLASSES = {'ㅏ': 'R1',
 'ㅐ': 'DEFAULT',
 'ㅑ': 'R2',
 'ㅒ': 'DEFAULT',
 'ㅓ': 'L1',
 'ㅔ': 'DEFAULT',
 'ㅕ': 'L2',
 'ㅖ': 'DEFAULT',
 'ㅗ': 'U1',
 'ㅘ': 'DEFAULT',
 'ㅙ': 'DEFAULT',
 'ㅚ': 'DEFAULT',
 'ㅛ': 'U2',
 'ㅜ': 'D1',
 'ㅝ': 'DEFAULT',
 'ㅞ': 'DEFAULT',
 'ㅟ': 'DEFAULT',
 'ㅠ': 'D2',
 'ㅡ': 'EU',
 'ㅢ': 'UI',
 'ㅣ': 'I'}

def split_source(source, newline_in=("\r\n","\n","\r"),
                 remove_trailing_newline=True, remove_leading_newline=False):
    if not newline_in or any(not s for s in newline_in):
        raise ValueError("nonempty input delimiters required")
    lines = re.split("|".join(re.escape(s) for s in sorted(newline_in,key=len,reverse=True)),source)
    for _ in range(len(lines) if remove_trailing_newline == -1 else int(remove_trailing_newline)):
        if lines and not lines[-1]: lines.pop()
        else: break
    for _ in range(len(lines) if remove_leading_newline == -1 else int(remove_leading_newline)):
        if lines and not lines[0]: lines.pop(0)
        else: break
    return lines or [""]


def classify(lines, nop_pattern=NOP_PATTERN):
    if len(nop_pattern)!=3 or any(len(row)!=3 for row in nop_pattern):
        raise ValueError("nop_pattern must be 3x3")
    if any(k not in TEMPLATES or not k.startswith("nop") for row in nop_pattern for k in row):
        raise ValueError("invalid padding template")
    h,w=len(lines),max(1,max(map(len,lines),default=0))
    if not any(lines): return [["nop_ignored"]*w for _ in lines]
    top=[next(r for r,s in enumerate(lines) if c<len(s)) for c in range(w)]
    bottom=[max(r for r,s in enumerate(lines) if c<len(s)) for c in range(w)]
    kinds=[]
    for r,line in enumerate(lines):
        row=[]
        for c in range(w):
            if c<len(line) and 0xAC00<=ord(line[c])<=0xD7A3:
                row.append(VOWEL_CLASSES[VOWELS[(ord(line[c])-0xAC00)//28%21]])
            else:
                row.append(nop_pattern[1-int(r<top[c])+int(r>bottom[c])][1+int(c>=len(line))])
        kinds.append(row)
    return kinds


def _assemble(kinds, naive_border):
    th,tw,left,templates,guards=HEIGHT,WIDTH,LEFT_GUARD,TEMPLATES,GUARDS
    h,w=len(kinds),len(kinds[0]); H,W=th*h+4,tw*w+left+2
    out=[["ㅇ"]*W for _ in range(H)]
    rows=(H-2,H-1,0,1); cols=(W-2,W-1,*range(left))
    mode=int(bool(naive_border))
    for j in range(w):
        g=guards[f"h{mode}{int(j==0)}"]
        start=-2 if j==0 else 0
        for i,row in enumerate(g):
            for c,ch in enumerate(row,start):
                out[rows[i]][left+tw*j+c]=ch
    for i in range(h):
        g=guards[f"v{mode}0"]
        for j,row in enumerate(g):
            for r,ch in enumerate(row):
                out[2+th*i+r][cols[j]]=TRANSPOSE[ch]
    for i,row in enumerate(kinds):
        for j,k in enumerate(row):
            for r,line in enumerate(templates[k]):
                out[2+th*i+r][left+tw*j:left+tw*(j+1)]=line
    return out


def compile_text(source, *, newline_in=("\r\n","\n","\r"),
                 naive_border=False, newline_out="\n",
                 remove_trailing_newline=True, remove_leading_newline=False,
                 nop_pattern=NOP_PATTERN, nop_character="ㅇ"):
    """Compile with the original geometry and serialization options."""
    if len(nop_character)!=1 or nop_character in "\r\n" or nop_character in newline_out:
        raise ValueError("filler must be one non-delimiter character")
    if not newline_out: raise ValueError("output delimiter must not be empty")
    lines=split_source(source,newline_in,remove_trailing_newline,remove_leading_newline)
    kinds=classify(lines,nop_pattern)
    th,tw,left,templates=HEIGHT,WIDTH,LEFT_GUARD,TEMPLATES
    out=_assemble(kinds,naive_border)
    for i,row in enumerate(kinds):
        for j,k in enumerate(row):
            if k.startswith("nop"): continue
            initial,rest=divmod(ord(lines[i][j])-0xAC00,588)
            final=rest%28
            for r,line in enumerate(templates[k]):
                for c,ch in enumerate(line):
                    if ch in OPS:
                        v={"차":0,"처":4,"초":8,"추":13}[ch]
                        # A source operation may itself be a no-op (ㅇ initial).
                        # Substitute after assembling; do not confuse it with filler.
                        out[2+th*i+r][left+tw*j+c]=chr(0xAC00+588*initial+28*v+final)
    return newline_out.join("".join(nop_character if ch=="ㅇ" else ch for ch in row) for row in out)+newline_out


def compile(source, out_file, newline_in=("\r\n","\n","\r"),
            naive_border=False, newline_out="\n", remove_trailing_newline=True,
            remove_leading_newline=False, nop_pattern=NOP_PATTERN, nop_character="ㅇ"):
    out_file.write(compile_text(source,newline_in=newline_in,naive_border=naive_border,
        newline_out=newline_out,remove_trailing_newline=remove_trailing_newline,
        remove_leading_newline=remove_leading_newline,nop_pattern=nop_pattern,
        nop_character=nop_character))


def _walk(grid, start, *, reverse=False, stop=None, wrap=None, allowed=None):
    """Concrete route walker. With wrap, require every global wrap to be unit-speed."""
    h,w=len(grid),len(grid[0]); x=start; seen=set(); operations=[]; velocity=None
    while 0<=x[0]<h and 0<=x[1]<w:
        if x==stop:return x,velocity,operations,seen
        if allowed is not None:assert x in allowed,("unexpected entry",x,stop)
        assert x not in seen,("cycle",x);seen.add(x)
        ch=grid[x[0]][x[1]];assert ch in MOVES,("reachable filler",x,ch)
        velocity=MOVES[ch]
        if ch in OPS:
            operations.append(x)
            if reverse:velocity=tuple(-d for d in velocity)
        y=tuple(a+b for a,b in zip(x,velocity))
        if wrap is not None and not (0<=y[0]<h and 0<=y[1]<w):
            assert sum(map(abs,velocity))==1,("nonunit global wrap",x,y)
            y=(y[0]%h,y[1]%w) if wrap else (0 if y[0]>=h else h-1 if y[0]<0 else y[0],0 if y[1]>=w else w-1 if y[1]<0 else y[1])
        x=y
    return x,velocity,operations,seen


def _contract(kind,d,p,reverse):
    if kind.startswith("nop"):
        ignored=kind=="nop_ignored" or kind=="nop_ignored_h" and d in "RL" or kind=="nop_ignored_v" and d in "DU"
        return d,p if ignored or p=="E1" else {"E2":"B","B":"E2"}[p],0
    if p=="B":return d,"E2",0
    if kind in ("D1","D2","U1","U2","L1","L2","R1","R2"):
        d,s=kind[0],kind[1]
    else:
        s="1" if p=="E1" else "2"
        if kind=="UI" or kind=="EU" and d in "DU" or kind=="I" and d in "RL":d=REVERSE[d]
    if reverse:d=REVERSE[d]
    return d,"E1" if s=="1" else "B",1


def verify():
    th,tw,left,templates,state_start,state_exit=HEIGHT,WIDTH,LEFT_GUARD,TEMPLATES,STATE_START,STATE_EXIT
    def arrival(actual, expected):
        if actual == expected: return True
        # A depth-zero entry may also be reached at speed two. Every
        # first cell has an absolute vowel; incoming speed is overwritten.
        return (actual[0] == expected[0]
                and actual[1] == tuple(2*d for d in expected[1]))
    local=0
    for k,grid in templates.items():
        used=set()
        for (d,p),(x,v) in state_start.items():
            for rev in ((False,True) if not k.startswith("nop") and p!="B" else (False,)):
                q,s,count=_contract(k,d,p,rev)
                y,u,ops,path=_walk(grid,x,reverse=rev)
                assert arrival((y,u),state_exit[q,s]) and len(ops)==count,(k,d,p,rev,y,u)
                for r,c in ops:
                    for dr,dc in (MOVES[grid[r][c]],tuple(-a for a in MOVES[grid[r][c]])):
                        assert grid[r+dr][c+dc] in ROUTES
                used.update(path);local+=1
        assert used=={(r,c) for r,row in enumerate(grid) for c,ch in enumerate(row) if ch!="ㅇ"}
    for (d,p),(x,v) in state_exit.items():
        dr,dc={"D":(1,0),"U":(-1,0),"R":(0,1),"L":(0,-1)}[d]
        assert ((x[0]-th*dr,x[1]-tw*dc),v)==state_start[d,p]
    borders=startups=0
    for h,w in ((1,1),(1,2),(2,1),(2,3),(3,2),(4,4)):
        for naive,wrap in itertools.product((False,True),repeat=2):
            g=_assemble([["DEFAULT"]*w for _ in range(h)],naive)
            H,W=len(g),len(g[0]);guard={(r,c) for r in range(H) for c in range(W) if r<2 or r>=H-2 or c<left or c>=W-2}
            used=set()
            first=tuple(a+b for a,b in zip(state_start["D","E1"][0],(2,left)))
            y,v,ops,path=_walk(g,(0,0),stop=first,wrap=wrap,allowed=guard)
            assert (y,v,ops)==(first,(1,0),[]);used.update(path);startups+=1
            for d in "DURL":
                for index in range(w if d in "DU" else h):
                    for p in ("E1","E2","B"):
                        er,ec=state_exit[d,p][0]
                        sr,sc=state_start[d,p if naive or p=="E1" else "E2"][0]
                        t=p if naive or p=="E1" else "E2"
                        if d=="D":a=(2+th*(h-1)+er,left+tw*index+ec);b=(2+sr,left+tw*index+sc)
                        elif d=="U":a=(2+er,left+tw*index+ec);b=(2+th*(h-1)+sr,left+tw*index+sc)
                        elif d=="R":a=(2+th*index+er,left+tw*(w-1)+ec);b=(2+th*index+sr,left+sc)
                        else:a=(2+th*index+er,left+ec);b=(2+th*index+sr,left+tw*(w-1)+sc)
                        y,v,ops,path=_walk(g,a,stop=b,wrap=wrap,allowed=guard)
                        assert arrival((y,v),(b,state_start[d,t][1])) and not ops,(h,w,naive,wrap,d,p,a,b,y,v)
                        used.update(path);borders+=1
            assert used=={(r,c) for r,c in guard if g[r][c]!="ㅇ"},("guard mask",h,w,naive)
    return {"local_tile_contracts":local,"seams":12,"border_contracts":borders,"startup_contracts":startups}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",nargs="?");p.add_argument("output",nargs="?")
    p.add_argument("--naive-border",action="store_true");p.add_argument("--verify",action="store_true")
    p.add_argument("--filler",default="ㅇ")
    args=p.parse_args()
    if args.verify:
        for k,v in verify().items():print(f"{k}: {v}")
        return
    if args.input:
        with open(args.input,encoding="utf-8",newline="") as f:source=f.read()
    else:source=sys.stdin.read()
    result=compile_text(source,naive_border=args.naive_border,nop_character=args.filler)
    if args.output:
        with open(args.output,"w",encoding="utf-8",newline="") as f:f.write(result)
    else:sys.stdout.write(result)


if __name__=="__main__":main()
