import sys; sys.path.insert(0,'tools'); from lang import *
import hxs,re
from capstone import *; md=Cs(CS_ARCH_X86,CS_MODE_32); md.skipdata=True
M=hxs.XMem('work/states_xbased1/slot1.hxs')
def dis(va,n):
    o=v2o(va)
    for i in md.disasm(d[o:o+n],va): print('  %x %s %s'%(i.address,i.mnemonic,i.op_str))
def refs(v): return [o2v(m.start()) for m in re.finditer(re.escape(struct.pack('<I',v)),d) if o2v(m.start())]
inv={pa:va for va,pa in M.m.items()}
def r2v(a): return inv.get(a&~0xfff,0)+(a&0xfff)
