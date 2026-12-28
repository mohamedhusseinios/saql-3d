"""C++ renders the final RGBA samples. Python packages those bytes losslessly."""
import sys
sys.dont_write_bytecode = True
import json,hashlib,math,struct,subprocess,zlib,re
from pathlib import Path
from array import array

ENGINE_FILES = ('saql.hpp','render.cpp','viewer.js')

def is_project(p):
    return any((p/name).is_file() for name in ('scene.cpp','product.cpp','views.json'))

def project_root(script):
    here = Path(script).resolve().parent
    if is_project(here): return here
    if here.name == 'scripts' and is_project(here.parent): return here.parent
    cwd = Path.cwd().resolve()
    if is_project(cwd): return cwd
    if here.name == 'scripts' and any((here.parent/e).is_dir() for e in ('engine','assets/engine')):
        return here.parent
    return here

def scene_source(root):
    for name in ('scene.cpp','product.cpp'):
        if (root/name).is_file(): return root/name
    raise SystemExit('Create scene.cpp for the requested 3D design first (legacy product.cpp is also supported).')

def find_engine(root):
    root = Path(root).resolve()
    candidates = [root/'engine', root/'assets'/'engine']
    for candidate in candidates:
        if all((candidate/name).is_file() for name in ENGINE_FILES):
            return candidate
    raise SystemExit('Saql engine not found. Copy the skill assets/engine/ to ./engine/ or ./assets/engine/ in ' + str(root))

def relative(root, path):
    return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
def digest(x): return hashlib.sha256(x).hexdigest()
def chunk(tag,data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
def png(w,h,rgba):
    stride=4*w
    if len(rgba)!=stride*h: raise ValueError('Incomplete render')
    rows=b''.join(b'\0'+rgba[y:y+stride] for y in range(0,len(rgba),stride))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+
            chunk(b'IDAT',zlib.compress(rows,7))+chunk(b'IEND',b''))
def render(root,exe,scene,out):
    views=json.loads((root/'views.json').read_text('utf8'))
    engine=find_engine(root)
    if not isinstance(views,dict) or not views:raise ValueError('Define at least one named view in views.json, for example hero')
    ids={p['id'] for p in scene['parts']}
    records={}
    for name,cfg in views.items():
        if not re.fullmatch('[A-Za-z0-9_-]+',name): raise ValueError('View id')
        if not isinstance(cfg,dict):raise ValueError('View must be an object: '+name)
        unknown=set(cfg)-{'size','yaw','pitch','distance','colors','parts','progress','omit'}
        if unknown: raise ValueError(str(unknown))
        w,h=cfg.get('size',[768,768])
        if not(64<=w<=3072 and 64<=h<=3072): raise ValueError('Size 64..3072')
        colors=cfg.get('colors',{});transforms=cfg.get('parts',{});omit=cfg.get('omit',[])
        if (set(colors)|set(omit)|set(transforms))-ids: raise ValueError('Unknown mesh id for '+name)
        parts=[p for p in scene['parts'] if p['id'] not in omit]
        if not parts:raise ValueError('View omits every part: '+name)
        buf=bytearray(struct.pack('<IIIfff',w,h,len(parts),cfg.get('yaw',0),cfg.get('pitch',0),cfg.get('distance',4)))
        for p in parts:
            n=len(p['vertices'])//6
            c=colors.get(p['id'],p['color'])
            if isinstance(c,str):c=int(c.lstrip('#'),16)
            progress=transforms.get(p['id'],cfg.get('progress',0))
            buf.extend(struct.pack('<III13f',n,len(p['indices']),c,p['rough'],p['metal'],*p['pivot'],*p['travel'],*p['axis'],p['angle'],progress))
            buf.extend(array('f',p['vertices']).tobytes())
            detail=p.get('detail')
            if detail is not None:
                if len(detail)!=n*4:raise ValueError('Expected AO, tint, u, v per vertex')
                buf.extend(array('f',(v for i in range(0,len(detail),4) for v in (detail[i]/255.,detail[i+1]/180.))).tobytes())
            else:buf.extend(struct.pack('<ff',1,1)*n)
            buf.extend(array('I',p['indices']).tobytes())
        rgba=subprocess.run([str(exe)],input=buf,stdout=subprocess.PIPE,check=True).stdout
        file=out/(name+'.png')
        content=png(w,h,rgba);file.write_bytes(content)
        records[file.name]=dict(sha256=digest(content),size=[w,h],view=name,renderer=relative(root,engine/'render.cpp'))
    return records
