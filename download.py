"""Restore BB-0544 using Python 3.10+ and only its standard library."""
import argparse,hashlib,zipfile,os,sys,time,urllib.request,shutil,concurrent.futures as cf
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE='https://github.com/wsd465/urban-meme/releases/download/BB0544-v1/'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for buf in iter(lambda:f.read(1048576),b''):h.update(buf)
 return h.hexdigest()
def checks(path):
 result={}
 for line in path.read_text('utf8').splitlines():
  h,n=line.split('  ',1)
  if len(h)!=64 or n in result or '..' in n or ':' in n or n.startswith(('/','\\')):raise ValueError(n)
  result[n]=h
 return result
def fetch(pair):
 name,h=pair
 if Path(name).name!=name or not name.endswith('.zip'):raise ValueError(name)
 p=cache/name
 if p.is_file() and sha(p)==h:return p
 if args.offline:raise RuntimeError('Missing or invalid '+name)
 tmp=p.with_suffix('.download')
 for i in range(5):
  try:
   req=urllib.request.Request(BASE+name,headers={'User-Agent':'Twelve-restore'})
   with urllib.request.urlopen(req,timeout=240) as src,tmp.open('wb') as dst:shutil.copyfileobj(src,dst,1048576)
   if sha(tmp)!=h:raise ValueError('SHA-256 mismatch')
   os.replace(tmp,p);print('Verified',name,flush=True);return p
  except Exception as e:print(name,type(e).__name__,flush=True);time.sleep(3+i*2)
 raise RuntimeError('Retry to resume at '+name)
def unpack(p):
 with zipfile.ZipFile(p) as arc:
  for member in arc.infolist():
   target=(out/member.filename).resolve()
   if dest not in target.parents or member.is_dir():raise ValueError(member.filename)
   if target.exists():
    if target.stat().st_size!=member.file_size:raise ValueError('Use a new output directory: '+str(target))
    continue
   target.parent.mkdir(exist_ok=True,parents=True);temp=target.with_suffix(target.suffix+'.tmp')
   with arc.open(member) as a,temp.open('wb') as b:shutil.copyfileobj(a,b,1048576)
   os.replace(temp,target)
 print('Extracted',p.name,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('directory');parser.add_argument('--cache');parser.add_argument('--offline',action='store_true');args=parser.parse_args()
 out=Path(args.directory).resolve();dest=(out/'BB-0544').resolve();cache=Path(args.cache).resolve() if args.cache else out/'Archives'
 if dest.parent!=out:raise ValueError('Invalid output directory')
 cache.mkdir(exist_ok=True,parents=True);files=checks(HERE/'Downloads.sha256')
 if len(files)!=121:raise ValueError('Expected 121 ZIP archives')
 with cf.ThreadPoolExecutor(4) as pool:
  for p in pool.map(fetch,files.items()):unpack(p)
 expected=checks(dest/'SHA256SUMS.txt')
 if sum(n.startswith('04_render/') for n in expected)!=1440:raise ValueError('Wrong frame count')
 for n,h in expected.items():
  p=(dest/n).resolve()
  if dest not in p.parents or sha(p)!=h:raise ValueError('Mismatch: '+n)
 print('OK | 1440 frames | 60 s |',dest)

