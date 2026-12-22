"""Copy stopped RC1/RC2/RC3 SQLite memory without changing its UUID or original."""
import argparse,fcntl,sqlite3,os
from pathlib import Path

def migrate(source,destination):
    source=Path(source).resolve();destination=Path(destination).resolve()
    if not source.is_file():raise FileNotFoundError(source)
    if source==destination or destination.exists():raise FileExistsError(destination)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with open(str(source)+'.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        src=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
        created=False
        try:
            if src.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('source integrity check failed')
            identity=src.execute("SELECT value FROM l2_meta WHERE key='identity'").fetchone()[0]
            fd=os.open(destination,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd);created=True
            dst=sqlite3.connect(destination)
            try:
                src.backup(dst)
                if dst.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('copy integrity check failed')
                if dst.execute("SELECT value FROM l2_meta WHERE key='identity'").fetchone()[0]!=identity:raise ValueError('identity mismatch')
            finally:dst.close()
            return identity
        except BaseException:
            if created:destination.unlink(missing_ok=True)
            raise
        finally:src.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');a=p.parse_args();print('Copied identity:',migrate(a.source,a.destination))
