"""Private transient preview in Linux runtime RAM, never in the persistent run directory."""
import hashlib,json,os,stat,time
from pathlib import Path

def preview_path(output,create=False):
    root=Path(os.environ.get('XDG_RUNTIME_DIR') or '/dev/shm')
    if not root.is_dir():root=Path('/dev/shm')
    key=hashlib.sha256(str(Path(output).resolve()).encode()).hexdigest()[:20]
    folder=root/f'ghost-senses-{os.getuid()}-{key}'
    if create:folder.mkdir(mode=0o700,parents=False,exist_ok=True)
    if folder.exists():
        info=folder.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077:raise PermissionError('Unsafe preview directory')
    return folder/'state.json'

def write_state(path,state):
    tmp=path.with_suffix('.tmp')
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w') as f:json.dump(state,f,ensure_ascii=False,allow_nan=False)
    tmp.replace(path)

def read_state(output):
    try:
        data=json.loads(preview_path(output).read_text());now=time.time()
        for x in data.values():
            if not isinstance(x,dict):continue
            if now-x.get('received',0)>10:
                x.pop('preview',None);x.pop('wave',None);x['stale']=True
            if now-x.get('interpretation_received',0)>15:x.pop('interpreted_preview',None)
        return data
    except (OSError,ValueError,TypeError):return {}
