#!/usr/bin/env python3
"""loop_opt - Loop optimizations: unroll, hoist, strength reduce."""
import argparse

class Instr:
    def __init__(self,op,dest=None,args=None):
        self.op,self.dest,self.args=op,dest,args or []
    def __repr__(self):
        if self.dest: return f"  {self.dest} = {self.op} {' '.join(str(a) for a in self.args)}"
        return f"  {self.op} {' '.join(str(a) for a in self.args)}"

def loop_invariant_motion(loop_body, loop_vars):
    hoisted=[];remaining=[]
    for i in loop_body:
        args_outside=all(a not in loop_vars or a.startswith("#") for a in i.args if isinstance(a,str))
        if i.dest and args_outside and i.op not in ("phi","br","br_if"):
            hoisted.append(i)
        else: remaining.append(i)
    return hoisted,remaining

def unroll(loop_body, factor=2):
    result=[]
    for _ in range(factor): result.extend(loop_body)
    return result

def strength_reduce(loop_body, induction_var):
    result=[]
    for i in loop_body:
        if i.op=="mul" and induction_var in i.args:
            other=[a for a in i.args if a!=induction_var]
            if other and other[0].startswith("#"):
                result.append(Instr("add",i.dest,[i.dest,other[0]]))
                continue
        result.append(i)
    return result

def main():
    p=argparse.ArgumentParser(description="Loop optimizer")
    p.add_argument("--opt",choices=["hoist","unroll","strength","all"],default="all")
    args=p.parse_args()
    loop=[
        Instr("mul","t1",["x","#4"]),Instr("add","y",["t1","offset"]),
        Instr("load","v",["y"]),Instr("add","sum",["sum","v"]),
        Instr("add","x",["x","#1"]),Instr("cmp","c",["x","n"]),
    ]
    loop_vars={"x","sum","v","y","t1","c"}
    print("Original loop:"); [print(i) for i in loop]
    if args.opt in ("hoist","all"):
        h,r=loop_invariant_motion(loop,loop_vars)
        if h: print(f"\nHoisted ({len(h)}):"); [print(f"  {i}") for i in h]
        print(f"Remaining:"); [print(i) for i in r]
    if args.opt in ("unroll","all"):
        u=unroll(loop[:2],2)
        print(f"\nUnrolled (x2, {len(u)} instrs):"); [print(i) for i in u[:6]]
    if args.opt in ("strength","all"):
        s=strength_reduce(loop,"x")
        print(f"\nStrength reduced:"); [print(i) for i in s]

if __name__=="__main__":
    main()
