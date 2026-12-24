"""Verify the frozen inputs. Download missing files without overwriting any existing evidence."""
from pathlib import Path
import hashlib,json,urllib.request
def verify():
    for name, meta in json.loads(Path('config/sources.json').read_text()).items():
        f=Path('raw')/name
        f.parent.mkdir(exist_ok=True)
        if not f.exists():
            with urllib.request.urlopen(meta['url'],timeout=90) as remote:
                data=remote.read()
            if hashlib.sha256(data).hexdigest()!=meta['sha256']:
                f.with_suffix(f.suffix+'.candidate').write_bytes(data)
                raise ValueError('Source changed. Review candidate in a separate release.')
            f.write_bytes(data)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=meta['sha256']:
            raise ValueError('Unexpected snapshot: '+name)
if __name__=='__main__': verify()
