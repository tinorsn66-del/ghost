"""Normalize invalid terminal surrogate escapes at the text boundary."""
def safe_text(text):
    if not isinstance(text,str):raise TypeError('text required')
    # Recover valid surrogateescape byte sequences where possible; replace isolated invalid bytes.
    return text.encode('utf-8','surrogateescape').decode('utf-8','replace') if not any(0xD800<=ord(c)<=0xDFFF and not 0xDC80<=ord(c)<=0xDCFF for c in text) else ''.join('\ufffd' if 0xD800<=ord(c)<=0xDFFF else c for c in text)
