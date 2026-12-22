"""L1-owned technical gate, not a general language model or memory writer."""
import hashlib, time
# Shared curriculum schema (canonical Finnish IDs, Finnish/English surfaces).
# Importing academy would import torch into the L1 owner; use a literal schema below.
from cortex_vocab import VOCAB, canonical
from ghost_live import validate_snapshot

def authorize(packet):
    text=canonical(packet)
    if text is None:raise ValueError('unsupported explicit concept')
    group=int.from_bytes(hashlib.sha256(repr(sorted(packet.items())).encode()).digest()[:4],'little')%(2000000//8192)
    return {'packet':dict(packet),'group':group,'scope':'technical shadow test only'}

def authorize_input(text,packet):
    if not isinstance(text,str) or canonical(packet)!=text:return None
    return authorize(packet)

def assess(decision,before,after,candidate,interpretation):
    validate_snapshot(before);validate_snapshot(after)
    if after['cycle']<=before['cycle'] or after['group']!=decision['group'] or not after['ack'] or not 0<=time.time()-after['wall_time']<=15:raise ValueError('invalid live measurement')
    expected=canonical(decision['packet'])
    return {'accepted':candidate==expected and interpretation==decision['packet'], 'publication':False,'memory_write':False,'scope':'restricted exact-match oracle; not general language competence'}
