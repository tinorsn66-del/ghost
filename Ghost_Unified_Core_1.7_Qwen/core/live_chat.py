"""One chat stream for local and mobile input. No remote command execution."""
import queue, threading, time, uuid
from unicode_text import safe_text
from collections import deque

class LiveChat:
    def __init__(self):
        self.incoming=queue.Queue(64)
        self.lock=threading.Lock()
        self.messages=deque()
        self.byte_budget=2*1024*1024
        self.bytes_used=0
        self.seq=0
        self.session=uuid.uuid4().hex
    def enqueue(self, text):
        if not isinstance(text,str) or not 1<=len(text.strip())<=2000 or len(text)>2000:
            raise ValueError('invalid chat text')
        text=safe_text(text).strip()
        if any(ord(c)<32 and c not in '\n\t' or 127<=ord(c)<=159 for c in text):
            raise ValueError('control characters')
        self.incoming.put_nowait(text)
    def publish(self,role,text,stamp=None):
        if role not in ('user','assistant'):raise ValueError('role')
        with self.lock:
            self.seq+=1
            self.messages.append({'id':self.seq,'role':role,'text':text,'time':time.time() if stamp is None else stamp})
            self.bytes_used+=len(text.encode('utf-8'))+128
            while self.bytes_used>self.byte_budget and len(self.messages)>1:
                old=self.messages.popleft();self.bytes_used-=len(old['text'].encode('utf-8'))+128
    def snapshot(self):
        with self.lock:return {'session':self.session,'messages':list(self.messages)}
