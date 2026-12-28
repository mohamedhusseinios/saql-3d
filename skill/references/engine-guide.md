# Saql engine guide

Saql builds procedural 3D geometry in C++17, exports the same mesh to WebGL 2 for interactive viewing, and renders still images with its native C++ renderer. Every visual asset must come from this code-driven pipeline. Do not use image-generation tools or import external images.

## Set up a project

Use a clean working project. Set `SKILL_DIR` to the directory containing this skill, then run from the working project:

```sh
cp "$SKILL_DIR"/*.py .
cp -R "$SKILL_DIR"/engine ./engine
```

Alternatively, keep the engine at `./assets/engine/`:

```sh
mkdir -p assets
cp -R "$SKILL_DIR"/engine ./assets/engine
```

If this skill is installed with the scripts under `scripts/` and the engine under `assets/engine/`, copy from `$SKILL_DIR/scripts/*.py` and `$SKILL_DIR/assets/engine` instead.

The scripts can also remain together in the project's `scripts/` folder. Run them from the project root. They look for `./engine/` first, then `./assets/engine/`. The scene source is `scene.cpp`; if it does not exist, the build falls back to the legacy `product.cpp`.

Requirements: Python 3 and a C++17 compiler on a little-endian machine. Set `CXX` to choose a compiler. Browser verification additionally needs Python Playwright and Chromium. No other engine dependencies are required.

## Define geometry

Create `scene.cpp` in the project root. Include `saql.hpp` and define `void buildScene(saql::Scene& s)`. The header supplies `main()`. Existing sources that define `void product(saql::Scene& s)` and include `"engine/saql.hpp"` remain supported.

```cpp
#include "saql.hpp"
using saql::V;

void buildScene(saql::Scene& s) {
  // A closed-looking cylindrical column, built as separate surfaces.
  s.patch("column", 48, 8, 0xB8B0A2, .65, 0,
          V{0,0,0}, V{0,0,0}, V{0,1,0}, 0,
          [](double u, double v) {
            double a = u * saql::tau, r = .4;
            return V{r*cos(a), .8 - 1.6*v, -r*sin(a)};
          });
}
```

Each surface is one indexed parametric patch:

```cpp
s.patch(id, nu, nv, rgb, rough, metal, pivot, travel, axis, angle, P);
```

- `id`: unique letters, digits, hyphens, or underscores. IDs beginning with `probe_` are reserved for calibration and cannot be delivered.
- `nu`, `nv`: subdivisions, each from 1 to 1024.
- `rgb`: sRGB color such as `0xB8B0A2`. `rough` and `metal` range from 0 to 1.
- `P(u,v)`: returns a `saql::V` for parameters in [0,1]². The normal is dP/du × dP/dv. Reverse either parameter to flip it. Avoid degenerate points where the derivative becomes zero, such as exact sphere poles; offset slightly from the poles.
- `pivot`, `travel`, `axis`, `angle`: at progress `t`, the part rotates around `pivot` along `axis` by `angle*t`, then moves by `travel*t`. Angles are in radians. Use a nonzero axis even for stationary parts. Parts with identical transforms move together.
- Y is up. The camera looks toward the origin from +Z. Center the whole design near the origin, typically within about one unit, and keep consistent proportions.

Build boxes from six planar patches, cylinders from a side and two caps, and complex objects by combining patches. For a disk cap, map a square onto the disk so the center is not a singular polar point. Both renderers shade the side facing the viewer.

## Define still views

Create `views.json`. One view is enough for a single object; add as many camera angles, states, or variants as the design needs.

```json
{
  "hero": {"size":[1024,768],"distance":4.2,"yaw":0.3,"pitch":0.15},
  "side": {"size":[768,768],"distance":4.5,"yaw":1.57},
  "exploded": {
    "size":[768,768],
    "distance":5.2,
    "progress":1,
    "parts":{"lid":0.5},
    "colors":{"body":"#216353"},
    "omit":["cover"]
  }
}
```

| Field | Meaning |
| --- | --- |
| `size` | Width and height, each 64–3072 pixels; default [768,768] |
| `yaw`, `pitch` | Camera orbit angles in radians; default 0 |
| `distance` | Camera distance from the origin; default 4 |
| `colors` | Per-part color overrides, as `"#RRGGBB"` or an integer |
| `progress` | Shared articulation progress; default 0 |
| `parts` | Per-part articulation progress overriding `progress` |
| `omit` | Part IDs to hide, useful for cutaways, layers, or alternate assemblies |

Name the primary view `hero` by convention. Color keys and other part references must match existing part IDs.

Run `python3 build.py` (or `python build.py`). It compiles and runs the scene, validates the mesh, and writes:

- `generated/scene.js`: the mesh as `window.SAQL_SCENE`.
- `generated/<view>.png`: transparent PNG renders.
- `generated/build.json`: geometry counts and SHA-256 hashes of sources and outputs.

`engine/render.cpp` computes projection, visibility, lighting, shadows, antialiasing, color, and alpha for every pixel. `native.py` only packages those pixels losslessly as PNG. Inspect untrusted scene source before compiling and running it. Rebuilding removes previously generated PNGs for views that were deleted, provided those files are unchanged.

## Display the scene

```html
<canvas id="scene" aria-label="Interactive 3D scene" data-saql-orbit
        style="width:100%;height:60vh"></canvas>
<img id="fallback" src="generated/hero.png" alt="Rendered 3D scene" hidden>
<script src="generated/scene.js"></script>
<script src="engine/viewer.js"></script>
<script>
const canvas = document.querySelector('#scene');
try {
  const view = saql(canvas);
  const camera = view.attachControls({yaw:0.3, pitch:0.15, distance:4.2});
  // Change a variant while preserving the current camera:
  // view.draw({...camera.get(), progress:1, colors:{column:'#216353'}});
} catch (error) {
  canvas.hidden = true;
  document.querySelector('#fallback').hidden = false;
}
</script>
```

If the engine is in `assets/engine/`, load `assets/engine/viewer.js` instead. Give the canvas explicit CSS dimensions.

- `saql(canvas, scene = window.SAQL_SCENE)` creates a viewer.
- `view.draw({yaw, pitch, distance, progress, parts, colors, omit})` draws one complete state. Omitted options revert to defaults, so keep the page's state in one object and pass all current values.
- `view.attachControls(options)` adds pointer dragging, pinch zoom, wheel zoom, keyboard controls, and automatic redraw on resize. Options: `yaw`, `pitch`, `distance`, `minDistance` (1.5), `maxDistance` (30), `wheel` (`false` disables wheel zoom; `"modifier"` zooms only with Ctrl or Cmd), and `onChange`.
- The returned controls provide `get()`, `set({yaw,pitch,distance})`, `reset()`, and `detach()`. Arrow keys rotate, + and − zoom, and Home or 0 resets when the canvas has focus.
- When attached controls are active, change the camera through `controls.set()` and spread `controls.get()` into every manual `view.draw()` call.
- `view.dispose()` releases GPU resources and removes attached controls.

Existing pages may implement their own controls instead of calling `attachControls()`; call `draw()` whenever the scene or canvas size changes. Add `data-saql-orbit` to the canvas only when dragging and left/right arrow keys rotate it, so browser verification tests those interactions.

The built-in materials are opaque with approximate studio lighting. The native renderer includes shadows; the WebGL viewer uses direct approximate lighting, so small differences between them are expected. Extend both renderers consistently when a project needs transparency, refraction, fluids, or other specialized effects. If WebGL 2 is unavailable, show a C++ render of the same scene and keep the essential information accessible.

Use rendered images wherever the page needs previews:

```html
<img data-saql-view="side" src="generated/side.png" alt="Side view">
```

## Audit and verify

Run from the project root:

```sh
python3 build.py
python3 audit.py
python3 verify.py
```

`audit.py` checks source and output hashes, PNG integrity, the C++ renderer record, and references to images. It rejects untracked images or videos, including embedded image data. Use inline SVG only for simple path-based interface icons. A project that only delivers PNG renders does not need an HTML page for the audit.

`verify.py` opens `index.html` at 1440×900 and 390×844. It checks WebGL 2 canvas health, nonblank pixels, geometry drawn from the current build, visibility, horizontal overflow, image provenance, and console and page errors. It runs with reduced motion enabled.

`journey.json` is optional. Without it, the verifier automatically exercises controls marked with `data-saql-control`:

```html
<button data-saql-control="view" id="side">Side</button>
<select data-saql-control="variant" aria-label="Finish">...</select>
<input data-saql-control="motion" type="range" min="0" max="1" step="0.01" aria-label="Open">
```

Each marked control is expected to change the rendered canvas. Controls already selected through `aria-pressed="true"` or `aria-selected="true"` are exempt. Add `data-saql-change="none"` to a control that may leave the canvas unchanged, such as a reset button at its initial state. A static scene with no controls is valid.

For custom interactions, create `journey.json`. It replaces automatic control discovery. Any stage names are allowed.

```json
[
  {"stage":"side view","click":"#side","changes":true},
  {"stage":"finish","select":{"selector":"#finish","value":"blue"},"changes":true},
  {"stage":"open","fill":{"selector":"#open","value":"1"},"changes":true},
  {"stage":"rotate","press":{"selector":"#scene","key":"ArrowLeft"},"changes":true},
  {"stage":"drag","drag":true,"changes":true},
  {"stage":"preview","items":["side"]}
]
```

Supported step fields: `stage`, `click`, `fill`, `select`, `press`, `drag`, `wheel`, `wait` (a selector that must become visible), `items` (rendered view names shown as visible images with `data-saql-view`), `changes`, and `canvas` (a selector for a specific canvas). `press` also accepts a key name as a string.

Set `SAQL_BROWSER` to a Playwright browser channel if needed. Results are written to `generated/browser.json`. Save inspection screenshots outside the project folder so they are not flagged as untracked assets. Start verification from the normal entry page. If automated tools are unavailable, document manual checks and their limits. These checks do not monitor external tools or prove design quality. Never include a real payment, submission, or destructive confirmation in a test journey.

## License

Derived from Saql (صَقْل), https://github.com/Pythonation/saql-3d-stores.

MIT License. Copyright (c) 2026 Pythonation (Python Arabic Community).

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
