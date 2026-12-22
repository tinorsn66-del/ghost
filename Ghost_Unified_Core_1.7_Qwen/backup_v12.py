"""Called while the original run session lock is held, before the runtime opens its DB."""
import hashlib,json,os,shutil,sqlite3,time
from pathlib import Path
from contextlib import closing

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def backup(run,dest,uid,language):
    run=run.resolve();dest=dest.resolve();language=language.resolve()
    if dest.is_relative_to(run) or run.is_relative_to(dest):raise ValueError('backup must be outside run')
    if dest.exists():
        marker=json.loads((dest/'BACKUP_COMPLETE.json').read_text())
        if marker['identity']!=uid or marker['run']!=str(run):raise ValueError('backup belongs to another run')
        for name,info in marker['files'].items():
            if not (dest/name).is_file() or (dest/name).stat().st_size!=info['bytes']:raise ValueError('backup incomplete')
        print('Existing pre-1.2 backup retained:',dest,flush=True);return
    dest.parent.mkdir(parents=True,exist_ok=True)
    paths={name:run/name for name in ('manifest.json','gpu.ckpt','gpu.ckpt.previous','live_state.json','gpu_diagnostics.log') if (run/name).is_file()}
    if not {'manifest.json','gpu.ckpt'}<=paths.keys():raise ValueError('existing GPU checkpoint required')
    paths['school05_latest.pt']=language
    required=sum(p.stat().st_size for p in paths.values())+(run/'ghost_test.db').stat().st_size
    if shutil.disk_usage(dest.parent).free<required+1024**3:raise OSError('not enough backup space')
    if os.stat(dest.parent).st_dev==os.stat(run).st_dev and shutil.disk_usage(run).free<required+8*1024**3:raise OSError('need backup size plus 8 GiB for GPU rotation')
    tmp=dest.with_name(dest.name+f'.partial-{time.time_ns()}');tmp.mkdir(mode=0o700)
    print('Creating verified pre-1.2 backup:',tmp,flush=True)
    with closing(sqlite3.connect((run/'ghost_test.db').as_uri()+'?mode=ro',uri=True)) as src,closing(sqlite3.connect(tmp/'ghost_test.db')) as out:
        src.backup(out)
        if out.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('backup DB integrity')
        if out.execute("SELECT value FROM l2_meta WHERE key='identity'").fetchone()[0]!=uid:raise ValueError('backup identity mismatch')
    info={}
    for name,p in paths.items():
        shutil.copy2(p,tmp/name)
        h=digest(tmp/name)
        if h!=digest(p):raise IOError('backup hash mismatch '+name)
        info[name]={'bytes':(tmp/name).stat().st_size,'sha256':h}
    info['ghost_test.db']={'bytes':(tmp/'ghost_test.db').stat().st_size,'sha256':digest(tmp/'ghost_test.db')}
    (tmp/'BACKUP_COMPLETE.json').write_text(json.dumps({'identity':uid,'run':str(run),'files':info},indent=2))
    for path in tmp.iterdir():
        with path.open('rb') as f:os.fsync(f.fileno())
    fd=os.open(tmp,os.O_RDONLY);os.fsync(fd);os.close(fd);tmp.rename(dest)
    fd=os.open(dest.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)
    print('BACKUP OK:',dest,flush=True)
