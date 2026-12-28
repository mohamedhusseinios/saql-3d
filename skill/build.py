"""Build a 3D scene from C++17. No downloads, external libraries or installation."""
import hashlib, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode=True
from native import render,digest,project_root,scene_source,find_engine,relative
root=project_root(__file__)
if sys.byteorder!='little': raise SystemExit('Little-endian build machine required')
if sys.argv[1:]: raise SystemExit('Usage: python build.py')
source=scene_source(root)
engine=find_engine(root)
out=root/'generated'
out.mkdir(exist_ok=True)
previous={}
if (out/'build.json').is_file():
    try: previous=json.loads((out/'build.json').read_text('utf8')).get('assets',{})
    except (ValueError,AttributeError): previous={}
for old in ['build.json','browser.json','PASS.json']:
    (out/old).unlink(missing_ok=True)
cxx=os.getenv('CXX') or next((shutil.which(k) for k in ['c++','g++','clang++','cl','zig'] if shutil.which(k)),None)
if not cxx: raise SystemExit('C++17 compiler unavailable. Set CXX to the executable path. No build claimed.')
# Support both the generic entry point and the original product() entry point.
text=source.read_text('utf8')
text=re.sub(r'/\*.*?\*/|//[^\n]*','',text,flags=re.S)
generic=bool(re.search(r'\bvoid\s+buildScene\s*\(',text))
legacy=bool(re.search(r'\bvoid\s+product\s*\(',text))
if generic and legacy: raise SystemExit('Define only one entry point: buildScene(saql::Scene&) or legacy product(saql::Scene&).')

includes=list(dict.fromkeys([root,engine,engine.parent]))
def compile_cpp(source,d,entry=False):
    exe=Path(d)/(source.stem+('.exe' if os.name=='nt' else ''))
    compiler=Path(cxx).stem.lower()
    if compiler=='cl':
        args=['/nologo','/std:c++17','/EHsc',*['/I'+str(p) for p in includes],str(source),'/Fe:'+str(exe)]
        if entry and generic: args.insert(0,'/DSAQL_GENERIC_ENTRY')
    else:
        args=(['c++'] if compiler=='zig' else [])+['-std=c++17','-O2',*[arg for p in includes for arg in ('-I',str(p))],str(source),'-o',str(exe)]
        if entry and generic: args.insert(0,'-DSAQL_GENERIC_ENTRY')
    subprocess.run([cxx,*args],cwd=d,check=True)
    return exe
with tempfile.TemporaryDirectory(dir=root) as d:
    exe=compile_cpp(source,d,entry=True)
    data=json.loads(subprocess.check_output([str(exe)],cwd=d))
def require(value,msg):
    if not value: raise SystemExit(msg)
ids=set()
triangles=vertices=0
for p in data['parts']:
    name=p['id']
    require(re.fullmatch('[a-zA-Z0-9_-]+',name) and name not in ids,'Invalid or duplicate part id')
    require(not name.startswith('probe_'),'Calibration geometry cannot be delivered')
    ids.add(name)
    v=p['vertices'];i=p['indices']
    require(v and len(v)%6==0 and all(map(math.isfinite,v)),'Invalid vertex data')
    require(i and len(i)%3==0 and min(i)>=0 and max(i)<len(v)//6,'Invalid triangles')
    require(0<=p['color']<=0xffffff and all(0<=p[k]<=1 for k in ('rough','metal')),'Invalid material')
    require(all(abs(sum(x*x for x in v[j:j+3])-1)<.002 for j in range(3,len(v),6)),'Normals must be unit vectors')
    vertices+=len(v)//6;triangles+=len(i)//3
require(ids and triangles,'Empty mesh')
def encode(x): return json.dumps(x,allow_nan=False,separators=(',',':'))
data['build']=hashlib.sha256(encode(data).encode()).hexdigest()[:16]
with tempfile.TemporaryDirectory(dir=root) as d:
    assets=render(root,compile_cpp(engine/'render.cpp',d),data,out)
# Remove only previously generated renders for views that no longer exist.
for name,info in previous.items():
    if name in assets or not re.fullmatch(r'[A-Za-z0-9_-]+\.png',name): continue
    old=out/name
    if old.is_file() and not old.is_symlink() and digest(old.read_bytes())==info.get('sha256'):
        old.unlink()
(out/'scene.js').write_text('window.SAQL_SCENE='+encode(data)+';\n',encoding='utf8')
report=dict(input=source.name,compiler=Path(cxx).name,build=data['build'],parts=sorted(ids),vertices=vertices,triangles=triangles)
report['assets']=assets
scripts=Path(__file__).resolve().parent
tracked=[source,root/'views.json',engine/'saql.hpp',engine/'render.cpp',engine/'viewer.js',scripts/'native.py',scripts/'build.py',out/'scene.js']
report['engine']=relative(root,engine)
report['sources']={}
for p in tracked:
    try: key=relative(root,p)
    except ValueError:
        raise SystemExit('Copy the Saql scripts into the working project before building: '+str(p))
    report['sources'][key]=digest(p.read_bytes())
(out/'build.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(encode(report))
