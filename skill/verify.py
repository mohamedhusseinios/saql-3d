"""Verify a Saql 3D scene on desktop and mobile. Requires Playwright."""
import sys
sys.dont_write_bytecode = True
import os, json, shutil
from pathlib import Path
from audit import audit, root, folder, check, load_scene

INSTRUMENT = r"""
(() => {
  const getContext = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, attrs) {
    if (type === 'webgl2') attrs = Object.assign({}, attrs || {}, {preserveDrawingBuffer: true});
    return getContext.call(this, type, attrs);
  };
  if (!window.WebGL2RenderingContext) return;
  window.saqlDraws = new WeakMap();
  const clear = WebGL2RenderingContext.prototype.clear;
  WebGL2RenderingContext.prototype.clear = function(...args) {
    if (args[0] & this.COLOR_BUFFER_BIT) window.saqlDraws.set(this.canvas, []);
    return clear.apply(this, args);
  };
  const draw = WebGL2RenderingContext.prototype.drawElements;
  WebGL2RenderingContext.prototype.drawElements = function(...args) {
    const result = draw.apply(this, args);
    if (args[0] === this.TRIANGLES) {
      const counts = window.saqlDraws.get(this.canvas) || [];
      counts.push(args[1]);
      window.saqlDraws.set(this.canvas, counts);
    }
    return result;
  };
})();
"""

CANVAS_STATE = r"""c => {
  const gl = c.getContext('webgl2');
  if (!gl) return {error: 'canvas has no WebGL 2 context'};
  if (gl.isContextLost()) return {error: 'WebGL 2 context lost'};
  const w = c.width, h = c.height;
  if (!w || !h) return {error: 'empty canvas'};
  const previous = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null);
  const data = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, data);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, previous);
  const err = gl.getError();
  let hash = 2166136261, covered = 0;
  for (let i = 0; i < data.length; i += 4) {
    if (data[i+3] > 0) covered++;
    hash = Math.imul(hash ^ data[i], 16777619);
    hash = Math.imul(hash ^ data[i+1], 16777619);
    hash = Math.imul(hash ^ data[i+2], 16777619);
    hash = Math.imul(hash ^ data[i+3], 16777619);
  }
  return {
    error: err ? 'WebGL error ' + err : null,
    width: w, height: h, covered,
    hash: (hash >>> 0).toString(16),
    build: c.dataset.saqlBuild,
    frames: Number(c.dataset.saqlFrames || 0),
    draws: window.saqlDraws.get(c) || []
  };
}"""

def subsequence(actual, expected):
    if not actual:
        return False
    it = iter(expected)
    return all(any(x == y for y in it) for x in actual)

def verify():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit('FAIL: verify.py requires Playwright for Python and a Chromium browser.')

    (folder/'browser.json').unlink(missing_ok=True)
    report = audit()
    check((root/'index.html').is_file(), 'index.html is required for browser verification')
    allowed = {(folder/k).as_uri() for k in report['assets']}
    journey = root/'journey.json'
    steps = json.loads(journey.read_text('utf8')) if journey.is_file() else None
    if steps is not None:
        check(isinstance(steps, list) and all(isinstance(s, dict) for s in steps), 'journey.json must be a list of steps')
        known = {'stage','click','wait','items','fill','select','press','drag','changes','canvas','wheel'}
        for s in steps:
            check(not (set(s)-known), 'unknown journey fields: ' + str(set(s)-known))

    scene = load_scene()
    expected = [len(m['indices']) for m in scene['parts']]
    results = []
    with sync_playwright() as pw:
        channel = os.environ.get('SAQL_BROWSER') or ('msedge' if sys.platform == 'win32' else None)
        args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] if sys.platform.startswith('linux') else []
        launch = dict(headless=True, args=args)
        if channel:
            launch['channel'] = channel
        elif not Path(pw.chromium.executable_path).exists():
            chrome = next((shutil.which(k) for k in ('google-chrome','google-chrome-stable','chromium','chromium-browser') if shutil.which(k)), None)
            if chrome:
                launch['executable_path'] = chrome
        browser = pw.chromium.launch(**launch)
        try:
            for width, height in [(1440, 900), (390, 844)]:
                errors, requests = [], set()
                mobile = width < 600
                p = browser.new_page(viewport={'width':width,'height':height}, reduced_motion='reduce',
                                     is_mobile=mobile, has_touch=mobile)
                p.set_default_timeout(4500)
                p.on('pageerror', lambda e: errors.append('page error: ' + str(e)))
                p.on('console', lambda m: errors.append('console error: ' + m.text) if m.type == 'error' else None)
                p.on('request', lambda r: requests.add(r.url.split('?')[0]) if r.resource_type in ['image','media'] else None)
                p.add_init_script(INSTRUMENT)
                selector = 'canvas[data-saql-build="' + report['build'] + '"]'

                def canvas(step=None):
                    custom = (step or {}).get('canvas')
                    return p.locator(custom).first if custom else p.locator(selector + ':visible').first

                def state(step=None):
                    c = canvas(step)
                    c.wait_for(state='visible')
                    return c.evaluate(CANVAS_STATE)

                def inspect(step=None):
                    urls = p.evaluate(r"""() => {
                      const urls = [];
                      for (const i of document.images) {
                        if (i.currentSrc || i.getAttribute('src')) urls.push(i.currentSrc || i.src);
                      }
                      for (const e of document.querySelectorAll('*')) {
                        for (const pseudo of [null, '::before', '::after']) {
                          const bg = getComputedStyle(e, pseudo).backgroundImage;
                          if (bg && bg !== 'none') {
                            for (const m of bg.matchAll(/url\(["']?(.*?)["']?\)/g)) urls.push(m[1]);
                          }
                        }
                      }
                      return urls;
                    }""")
                    bad = {u.split('?')[0] for u in urls if u} | requests
                    check(not bad-allowed, 'non-native images ' + str(bad-allowed)[:220])
                    check(not errors, str(errors))
                    canvases = [canvas(step)] if (step or {}).get('canvas') else [
                        p.locator(selector).nth(i) for i in range(p.locator(selector).count())
                        if p.locator(selector).nth(i).is_visible()
                    ]
                    check(canvases, 'no visible canvas rendered from the current C++ build')
                    for c in canvases:
                        s = c.evaluate(CANVAS_STATE)
                        check(not s.get('error'), str(s.get('error')))
                        check(s['build'] == report['build'], 'canvas does not match current C++ build')
                        check(s['frames'] > 0 and s['covered'] > 0, 'WebGL canvas is blank')
                        check(subsequence(s['draws'], expected), 'draws differ from C++ scene')
                    overflow = p.evaluate('document.documentElement.scrollWidth - window.innerWidth')
                    check(overflow <= 2, f'horizontal overflow of {overflow}px at viewport width {width}')

                def drag(step=None):
                    c = canvas(step)
                    c.scroll_into_view_if_needed()
                    r = c.bounding_box()
                    x, y = r['x'] + r['width']/2, r['y'] + r['height']/2
                    p.mouse.move(x, y)
                    p.mouse.down()
                    p.mouse.move(x + min(100, r['width']/4), y + min(30, r['height']/6), steps=6)
                    p.mouse.up()

                def run(step):
                    before = state(step)
                    if 'click' in step:
                        p.locator(step['click']).first.click()
                    if 'fill' in step:
                        f = step['fill']
                        p.locator(f['selector']).first.fill(str(f['value']))
                    if 'select' in step:
                        f = step['select']
                        p.locator(f['selector']).first.select_option(str(f['value']))
                    if 'press' in step:
                        f = step['press']
                        if isinstance(f, str):
                            p.keyboard.press(f)
                        else:
                            p.locator(f['selector']).first.press(f['key'])
                    if step.get('drag'):
                        drag(step)
                    if 'wheel' in step:
                        canvas(step).hover()
                        p.mouse.wheel(0, float(step['wheel']))
                    if 'wait' in step:
                        p.locator(step['wait']).first.wait_for(state='visible')
                    p.wait_for_timeout(250)
                    inspect(step)
                    if step.get('changes'):
                        after = state(step)
                        check(after['hash'] != before['hash'], 'interaction did not change the 3D scene: ' + str(step.get('stage', step)))
                    for item in step.get('items', []):
                        check((folder/(item+'.png')).as_uri() in allowed, 'unknown rendered view ' + item)
                        target = p.locator('img[data-saql-view="' + item + '"]:visible').first
                        target.wait_for(state='visible')
                        target.scroll_into_view_if_needed()
                        target.evaluate('img => img.decode()')
                        uri = target.evaluate('img => img.currentSrc')
                        check(uri.split('?')[0] == (folder/(item+'.png')).as_uri(), 'wrong render for ' + item)
                        check(target.evaluate('i => i.naturalWidth > 0 && i.width > 0 && i.height > 0'), 'bad image ' + item)
                    inspect(step)

                p.goto((root/'index.html').as_uri())
                p.wait_for_timeout(550)
                c = canvas()
                c.wait_for(state='visible')
                inspect()
                r = c.bounding_box()
                check(r and r['width'] >= 20 and r['height'] >= 20, '3D canvas is too small')
                c.scroll_into_view_if_needed()
                style = p.add_style_tag(content='*{animation-play-state:paused!important;transition:none!important}')
                before = p.screenshot()
                css = c.evaluate('c => {const old=c.style.cssText;c.style.setProperty("opacity","0","important");return old}')
                try:
                    check(p.screenshot() != before, '3D canvas is invisible or obscured')
                finally:
                    c.evaluate('(c,s) => c.style.cssText=s', css)
                    style.evaluate('s => s.remove()')

                checked = []
                if steps is not None:
                    for step in steps:
                        run(step)
                        checked.append(step.get('stage', 'step'))
                else:
                    controls = p.locator('[data-saql-control]')
                    for i in range(controls.count()):
                        control = controls.nth(i)
                        if not control.is_visible() or not control.is_enabled():
                            continue
                        info = control.evaluate("""(e, i) => {
                          e.setAttribute('data-saql-test-index', String(i));
                          return {
                            tag: e.tagName.toLowerCase(), type: e.type || '',
                            value: e.value ?? '', min: e.min || '0', max: e.max || '100',
                            active: e.getAttribute('aria-pressed') === 'true' || e.getAttribute('aria-selected') === 'true',
                            kind: e.getAttribute('data-saql-control'),
                            change: e.getAttribute('data-saql-change'),
                            options: e.tagName === 'SELECT' ? Array.from(e.options).filter(o => !o.disabled).map(o => o.value) : []
                          };
                        }""", i)
                        sel = f'[data-saql-test-index="{i}"]'
                        step = {'stage': info['kind'] or f'control-{i+1}',
                                'changes': not info['active'] and info['change'] != 'none'}
                        if info['tag'] == 'select':
                            choices = [o for o in info['options'] if o != info['value']]
                            if not choices:
                                continue
                            step['select'] = {'selector':sel, 'value':choices[0]}
                        elif info['tag'] == 'input' and info['type'] == 'range':
                            value = info['min'] if float(info['value']) == float(info['max']) else info['max']
                            step['fill'] = {'selector':sel, 'value':value}
                        else:
                            step['click'] = sel
                        run(step)
                        checked.append(step['stage'])
                    if p.locator(selector + '[data-saql-orbit]').count():
                        run({'stage':'orbit', 'drag':True, 'changes':True})
                        checked.append('orbit')
                        run({'stage':'keyboard', 'press':{'selector':selector, 'key':'ArrowLeft'}, 'changes':True})
                        checked.append('keyboard')

                p.wait_for_timeout(100)
                inspect()
                results.append(dict(viewport=[width,height], stages=checked, draws=len(expected), webgl2=True))
                p.close()
        finally:
            browser.close()
    result = {'build':report['build'], 'triangles':report['triangles'], 'checks':results}
    (folder/'browser.json').write_text(json.dumps(result, indent=2), 'utf8')
    print('PASS', result)

if __name__ == '__main__':
    verify()
