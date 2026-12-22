"""Optional structured terminal interface. Text is preserved, not silently turned into facts."""
import argparse,json,shlex
from pathlib import Path
from red_runtime import Runtime

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('runs/interactive'));a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    with Runtime(a.output/'ghost_test.db') as r:
        print('Ghost RC7 | /status | /observe "subject" "relation" "object" | /infer "subject" | /feedback action true|false | /exit')
        print('Plain text is recorded as user input; full language understanding is not implemented.')
        while True:
            try:line=input('You: ').strip()
            except (EOFError,KeyboardInterrupt):break
            if not line:continue
            if line=='/exit':break
            try:
                if line.startswith('/'):
                    cmd,*args=shlex.split(line)
                    if cmd=='/status' and not args:result=r.call('status')
                    elif cmd=='/observe' and len(args)==3:result=r.call('observe',*args,'user.cli')
                    elif cmd=='/infer' and len(args)==1:result=r.call('infer',args[0])
                    elif cmd=='/feedback' and len(args)==2 and args[1] in ('true','false'):result=r.call('feedback',args[0],args[1]=='true')
                    else:raise ValueError('invalid command')
                else:result={'stored_experience':r.call('observe_text',line,'user.cli')}
                print(json.dumps(result,ensure_ascii=False,indent=2))
            except (ValueError,RuntimeError) as e:print('Error:',e)
if __name__=='__main__':main()
