# design-owner: client:Strategy because this records review of its treasury feed images.
"""Record that an operator opened the exact 282px feed images; an attestation bound to bytes, not proof of comprehension."""
import argparse,json,hashlib
from pathlib import Path
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('package',type=Path);p.add_argument('--version',required=True);p.add_argument('--viewer',required=True);p.add_argument('--how',required=True);a=p.parse_args()
 r=a.package.resolve()/'rounds'/a.version;viewed={f.name[:-8]:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((r/'feed').glob('*-282.png'))}
 (r/'checks/feed-view.json').write_text(json.dumps({'viewer':a.viewer,'how':a.how,'viewed':viewed,'limit':'Operator attestation of viewing these exact bytes at feed width; not a human reader test.'},indent=2)+'\n');print(len(viewed),'feed images recorded')
