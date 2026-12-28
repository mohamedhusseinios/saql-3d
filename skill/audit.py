"""Check that every project image and scene asset comes from the C++ build."""
import sys
sys.dont_write_bytecode = True
import json, re, struct, zlib
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from native import digest, project_root, scene_source, find_engine, relative

root = project_root(__file__)
folder = root / 'generated'

def check(ok, reason):
    if not ok:
        raise SystemExit('FAIL: ' + reason)

def load_scene():
    text = (folder / 'scene.js').read_text('utf8').strip()
    prefix = 'window.SAQL_SCENE='
    check(text.startswith(prefix) and text.endswith(';'), 'invalid generated/scene.js')
    return json.loads(text[len(prefix):-1])

def png_size(content, name):
    check(content[:8] == b'\x89PNG\r\n\x1a\n', 'invalid PNG ' + name)
    offset = 8
    size = None
    compressed = bytearray()
    ended = False
    while offset + 12 <= len(content):
        length = struct.unpack('>I', content[offset:offset+4])[0]
        kind = content[offset+4:offset+8]
        end = offset + 8 + length
        check(end + 4 <= len(content), 'truncated PNG ' + name)
        data = content[offset+8:end]
        crc = struct.unpack('>I', content[end:end+4])[0]
        check(zlib.crc32(kind + data) & 0xffffffff == crc, 'corrupt PNG ' + name)
        if kind == b'IHDR':
            w, h, depth, color = struct.unpack('>IIBB', data[:10])
            check(depth == 8 and color == 6, 'unexpected PNG format ' + name)
            size = [w, h]
        elif kind == b'IDAT':
            compressed.extend(data)
        elif kind == b'IEND':
            ended = True
            break
        offset = end + 4
    check(size is not None and ended, 'incomplete PNG ' + name)
    try:
        pixels = zlib.decompress(bytes(compressed))
    except zlib.error:
        check(False, 'invalid PNG pixels ' + name)
    check(len(pixels) == size[1] * (1 + size[0] * 4), 'invalid PNG dimensions ' + name)
    return size

class PageAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.scripts = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('img', 'source', 'input') and (tag != 'input' or a.get('type') == 'image'):
            if a.get('src'):
                self.images.append(a['src'])
            if a.get('srcset'):
                for candidate in a['srcset'].split(','):
                    if candidate.strip():
                        self.images.append(candidate.strip().split()[0])
        if tag == 'link':
            rel = (a.get('rel') or '').lower().split()
            if 'icon' in rel or 'apple-touch-icon' in rel or (a.get('as') == 'image'):
                if a.get('href'):
                    self.images.append(a['href'])
        if tag == 'script' and a.get('src'):
            self.scripts.append(a['src'])

def audit():
    check((folder/'build.json').is_file(), 'run python build.py first')
    report = json.loads((folder/'build.json').read_text('utf8'))
    source = scene_source(root)
    engine = find_engine(root)
    scripts = Path(__file__).resolve().parent
    check(report.get('input') == source.name, 'scene source changed; rebuild')
    check(report.get('engine') == relative(root, engine), 'engine location changed; rebuild')
    required = {relative(root, p) for p in [
        source, root/'views.json', engine/'saql.hpp', engine/'render.cpp',
        engine/'viewer.js', scripts/'native.py', scripts/'build.py', folder/'scene.js'
    ]}
    sources = report.get('sources', {})
    check(required <= set(sources), 'build manifest is missing required sources; rebuild')
    assets = report.get('assets', {})
    views = json.loads((root/'views.json').read_text('utf8'))
    check(assets and set(assets) == {name+'.png' for name in views}, 'rendered images do not match views.json')
    allowed = {'generated/'+name: info['sha256'] for name, info in assets.items()}
    for rel, sha in {**sources, **allowed}.items():
        p = root/rel
        check(not Path(rel).is_absolute() and root.resolve() in p.resolve().parents, 'manifest path outside project ' + rel)
        check(p.is_file() and digest(p.read_bytes()) == sha, 'missing or stale source/render ' + rel)
    renderer = relative(root, engine/'render.cpp')
    for name, info in assets.items():
        check(info.get('renderer') == renderer, 'image was not produced by the C++ renderer ' + name)
        check(png_size((folder/name).read_bytes(), name) == info.get('size'), 'PNG size mismatch ' + name)
    scene = load_scene()
    check(scene.get('build') == report.get('build') and scene.get('parts'), 'scene.js does not match build')

    allowed_paths = {(root/x).resolve() for x in allowed}
    def local_path(path, url):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return None
        local = unquote(parsed.path)
        if local.startswith('/'):
            return (root/local.lstrip('/')).resolve()
        return (path.parent/local).resolve()

    for path in root.rglob('*'):
        relpath = path.relative_to(root)
        rel = relpath.as_posix()
        if any(x in relpath.parts for x in ('.git', '.venv', 'node_modules', '__pycache__')):
            continue
        check(not path.is_symlink(), 'link outside site manifest ' + rel)
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        if ext in {'.png','.webp','.jpg','.jpeg','.gif','.avif','.bmp','.ico','.tif','.tiff','.heic','.svg','.apng','.jxl','.webm','.mp4','.mov'}:
            check(rel in allowed, 'untracked image or video ' + rel)
        if ext in {'.html','.htm','.css','.js','.mjs','.jsx','.ts','.tsx'} and rel != 'generated/scene.js':
            content = path.read_text('utf8')
            check(not re.search(r'data\s*:\s*(?:image|video)/|<image\b|<video\b|<picture\b[^>]*src=', content, re.I), 'embedded image or video ' + rel)
            for url in re.findall(r'url\(\s*["\x27]?([^"()][^"()]*)\)', content, re.I):
                url = url.strip().strip('"\x27').strip()
                if not url or url.startswith('#') or re.search(r'\.(?:woff2?|ttf|otf)(?:\?|$)', url, re.I):
                    continue
                check(local_path(path, url) in allowed_paths, 'untracked CSS url ' + url)
            if ext in {'.html', '.htm'}:
                page = PageAssets()
                page.feed(content)
                for url in page.images:
                    check(local_path(path, url) in allowed_paths, 'untracked image reference ' + url + ' in ' + rel)
                for url in page.scripts:
                    target = local_path(path, url)
                    if urlsplit(url).path.endswith('/viewer.js') or urlsplit(url).path == 'viewer.js':
                        check(target == (engine/'viewer.js').resolve(), 'page loads a different viewer: ' + url)
                    if urlsplit(url).path.endswith('generated/scene.js'):
                        check(target == (folder/'scene.js').resolve(), 'page loads a different scene: ' + url)
    return report

if __name__ == '__main__':
    print('Native asset audit OK:', list(audit()['assets']))
