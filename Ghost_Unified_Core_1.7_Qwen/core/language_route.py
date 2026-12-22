"""Bounded shared language routing; no unsupported free-text claims."""
import re

def translation_word(text):
    s=text.strip().rstrip('?! .')
    patterns=(r'käännä\s*:\s*(\w+)',r'käännä\s+(\w+)(?:\s+(?:englanniksi|suomeksi))?',r'mikä\s+on\s+(\w+)\s+(?:englanniksi|suomeksi)',r'miten\s+(\w+)\s+sanotaan\s+(?:englanniksi|suomeksi)',r'what\s+is\s+(\w+)\s+in\s+(?:finnish|english)',r'translate\s+(\w+)')
    for pat in patterns:
        m=re.fullmatch(pat,s,re.I)
        if m:return m.group(1).casefold()
    return None

def inspect_input(text,academy):
    tokens=list(dict.fromkeys(re.findall(r'[^\W_]+',text.casefold())))
    # Vocabulary membership is only a cue, not sentence understanding.
    known=[w for w in tokens if w in academy.lookup] if academy else []
    word=translation_word(text)
    lexical=None
    if word is not None and academy:
        lexical=academy.lexical(word) or {}
        # Do not return an opposite-language translation when target was explicit.
        target=0 if re.search(r'\b(?:suomeksi|finnish)\s*[?!.]*$',text,re.I) else 1 if re.search(r'\b(?:englanniksi|english)\s*[?!.]*$',text,re.I) else None
        if target is not None and lexical:
            entries=academy.lookup.get(word,[])
            if len(entries)!=1 or 1-entries[0][1]!=target:lexical={}
    return lexical, {'tokens':len(tokens),'known_vocabulary_cues':len(known),'translation_requested':word is not None,'meaning_verified':False}
