"""L4 pure text measurements. Does not interpret intent or choose an action."""
from collections import Counter
import re,hashlib

def analyze_text(payload):
    text=payload['text']
    if not isinstance(text,str):raise ValueError('text required')
    words=re.findall(r'[^\W_]+',text.casefold(),re.UNICODE)
    return {'sha256':hashlib.sha256(text.encode()).hexdigest(),'characters':len(text),'words':len(words),'terms':dict(Counter(words)),'scope':'lexical measurements only; no semantic interpretation'}
