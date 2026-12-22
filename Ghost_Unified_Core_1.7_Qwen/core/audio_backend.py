"""Optional offline audio recognition worker. Models must already exist locally."""
import argparse,base64,json,os,threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer

class AudioModels:
    def __init__(self,ast,whisper,threads=3,language='fi'):
        os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'
        import numpy as np
        self.np=np;self.language=language;self.model_name=[];self.ast=None;self.whisper=None
        if ast:
            import torch
            from transformers import AutoFeatureExtractor,AutoModelForAudioClassification
            torch.set_num_threads(threads);self.torch=torch
            self.extractor=AutoFeatureExtractor.from_pretrained(str(ast),local_files_only=True,trust_remote_code=False)
            self.ast=AutoModelForAudioClassification.from_pretrained(str(ast),local_files_only=True,trust_remote_code=False,use_safetensors=True).eval();self.model_name.append('AST AudioSet')
        if whisper:
            from faster_whisper import WhisperModel
            self.whisper=WhisperModel(str(whisper),device='cpu',compute_type='int8',cpu_threads=threads,local_files_only=True);self.model_name.append('Whisper base multilingual')
    def process(self,raw):
        np=self.np;audio=np.frombuffer(raw,dtype='<i2').astype(np.float32)/32768.;labels=[];transcript='';desc=[]
        if self.ast:
            inputs=self.extractor(audio,sampling_rate=16000,return_tensors='pt')
            with self.torch.inference_mode():scores=self.ast(**inputs).logits[0].sigmoid();values,indices=scores.topk(5)
            labels=[{'category':'sound','label':str(self.ast.config.id2label[int(i)]),'score':float(v)} for v,i in zip(values.tolist(),indices.tolist())]
            desc.append('Ääniympäristön malliehdotukset: '+', '.join(x['label'] for x in labels))
        if self.whisper:
            segments,info=self.whisper.transcribe(audio,language=self.language or None,vad_filter=True,beam_size=1,condition_on_previous_text=False)
            transcript=' '.join(s.text.strip() for s in segments if s.text.strip()).strip()
            if transcript:desc.append('Mahdollista puhetta tunnistettu')
        return {'model':'; '.join(self.model_name),'description':'. '.join(desc),'transcript':transcript,'labels':labels}

def main():
    p=argparse.ArgumentParser();p.add_argument('--ast',type=Path);p.add_argument('--whisper',type=Path);p.add_argument('--threads',type=int,default=3);p.add_argument('--language',default='fi');a=p.parse_args()
    if not (a.ast or a.whisper):p.error('Anna vähintään yksi paikallinen mallihakemisto')
    for path in (a.ast,a.whisper):
        if path and not path.is_dir():p.error('Mallihakemisto puuttuu: '+str(path))
    models=AudioModels(a.ast,a.whisper,a.threads,a.language)
    class Handler(BaseHTTPRequestHandler):
        def setup(self):super().setup();self.connection.settimeout(4)
        def do_POST(self):
            try:
                if self.path!='/interpret':self.send_error(404);return
                if self.headers.get('Transfer-Encoding'):raise ValueError('transfer')
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=180000:raise ValueError('size')
                raw=base64.b64decode(json.loads(self.rfile.read(n))['pcm'],validate=True)
                if not 32000<=len(raw)<=128000 or len(raw)%2:raise ValueError('PCM')
                body=json.dumps(models.process(raw),ensure_ascii=False,allow_nan=False).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            except (ValueError,KeyError,TypeError):self.send_error(400)
            except Exception as exc:print('Audio inference error:',type(exc).__name__,flush=True);self.send_error(503)
        def log_message(self,*args):pass
    with HTTPServer(('127.0.0.1',8791),Handler) as server:
        print('Ghost L4 audio: 127.0.0.1:8791 · local models loaded',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
if __name__=='__main__':main()
