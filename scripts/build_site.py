"""Create a runtime-only Pages artifact and hash inventory."""
from pathlib import Path
import hashlib,json,shutil
r=Path(__file__).resolve().parent.parent
files=sorted(p for p in (r/'site').rglob('*') if p.is_file())
assert files and not any(p.suffix in ('.pdf','.py','.zip') for p in files)
manifest={str(p.relative_to(r/'site')):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
out=r/'_site'
if out.exists():shutil.rmtree(out)
shutil.copytree(r/'site',out)
(r/'SITE_MANIFEST.json').write_text(json.dumps({'files':manifest},indent=2)+'\n')
print(json.dumps({'runtime_files':len(files),'runtime_bytes':sum(p.stat().st_size for p in files)}))
