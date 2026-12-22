#!/usr/bin/env python3
"""Scalar OpenSTA netlist emitter adapted from round5 map.py."""
import argparse, hashlib, json, os, re, shutil, subprocess
from pathlib import Path

TOP='Dot'
NUM=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'

def emit(m,libtypes):
    # Scalar structural connectivity from mapped Yosys JSON; no remapping.
    ports=m['ports']; cells=m['cells']; names={}; declarations=[]; aliases=[]
    ident=lambda x: re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',x)
    def sig(b):
        if isinstance(b,int): return names.setdefault(b,f'n_{b}')
        if b in ('0','1'): return "1'b"+b
        raise ValueError(f'Unknown constant {b!r}; inspect mapped netlist rather than silently tie it off')
    for direction in ('input','output'):
        for name,p in ports.items():
            if p['direction']!=direction: continue
            assert ident(name),name
            bits=p['bits']; assert not p.get('upto',0) and not p.get('offset',0),name
            declarations.append(f'  {direction} '+(f'[{len(bits)-1}:0] ' if len(bits)>1 else '')+name+';')
            for i,b in enumerate(bits):
                pin=f'{name}[{i}]' if len(bits)>1 else name
                if direction=='input':
                    assert isinstance(b,int) and b not in names,(name,b)
                    names[b]=pin
                elif isinstance(b,int) and b not in names: names[b]=pin
                else: aliases.append(f'  assign {pin} = {sig(b)};')
    assert len(declarations)==len(ports),'Unexpected port direction'
    # Identify registered VDOT result bits before stripping internal names.
    target_bits=set(); target_names=[]
    for name,net in m['netnames'].items():
        if re.search(r'out(?:Vdot|Sparse)Result',name,re.I):
            target_names.append(name); target_bits.update(b for b in net['bits'] if isinstance(b,int))
    instances=[]; targets=[]
    for i,(oldname,c) in enumerate(cells.items()):
        typ=c['type']; assert typ in libtypes and ident(typ),(oldname,typ)
        assert not c.get('parameters'),(oldname,c.get('parameters'))
        pins=c['connections']; con=[]
        for pin,bits in pins.items():
            assert ident(pin) and len(bits)==1,(oldname,pin,bits)
            con.append(f'.{pin}({sig(bits[0])})')
        instances.append(f'  {typ} u_{i} ('+', '.join(con)+');')
        if 'D' in pins and ('DFF' in typ or 'SDFF' in typ) and any(b in target_bits for q in ('Q','QN') for b in pins.get(q,[])):
            targets.append(f'u_{i}/D')
    wires=[f'  wire {n};' for n in names.values() if re.fullmatch(r'n_\d+',n)]
    return '\n'.join([f'module {TOP}('+', '.join(ports)+');',*declarations,*wires,*instances,*aliases,'endmodule','']),target_names,targets
