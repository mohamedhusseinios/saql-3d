# Saql 3D Design | C++ rendering only, for any 3D design

**Before choosing tools, commit to code-driven rendering for every scene. Do not use any tool, service, or model that generates or edits images, even for experiments or planning.**

Use C++ for every rendered asset, from the first screen to the last. Do not call or delegate to image generators. This applies to every page, including previews and temporary assets.

This package builds any code-driven 3D design: a standalone object, sculpture, architectural or interior model, mechanical part, animated assembly, educational model, interactive configurator, web 3D scene, or a store only when one is requested.

Read [SKILL.md](SKILL.md) before choosing any tool. The full engine reference is [references/engine-guide.md](references/engine-guide.md), and visual refinement is covered in [references/studio-polish.md](references/studio-polish.md).

## Connect the design to the engine

1. Copy the scripts (`build.py`, `native.py`, `audit.py`, `verify.py`) and the `engine/` folder into a clean working project.
2. Create `scene.cpp` next to `build.py`. Include `"saql.hpp"` (or `"engine/saql.hpp"`) and write `void buildScene(saql::Scene& s)`. The entry point is in the header. Legacy sources named `product.cpp` that define `void product(saql::Scene& s)`, such as the lamp example, still build unchanged. Use `s.patch(id,nu,nv,rgb,rough,metal,pivot,travel,axis,angle,P)` for each surface. `P(u,v)` returns a `saql::V` over [0,1]². Y is up, the camera looks toward the origin from +Z, and angles are in radians. Give each surface a unique ID of letters, digits, hyphens, or underscores.
3. Create `views.json` as in the example below, then run `python3 build.py` (or `python build.py`). Set `CXX` to choose a compiler. The script compiles and runs the source, validates the mesh, and writes `generated/scene.js`, `generated/build.json`, and PNG files from the C++ renderer. Inspect untrusted source before running it.
4. Connect the scene to the page. The canvas needs explicit CSS dimensions. This is the smallest possible setup:

```html
<canvas id="scene" aria-label="Interactive 3D scene" data-saql-orbit style="width:100%;height:60vh"></canvas>
<img id="fallback" src="generated/hero.png" alt="Rendered 3D scene" hidden>
<script src="generated/scene.js"></script>
<script src="engine/viewer.js"></script>
<script>
const canvas = document.querySelector('#scene');
try {
  const view = saql(canvas);
  view.attachControls({yaw:0.16, pitch:0, distance:4.2});
} catch (error) {
  canvas.hidden = true;
  document.querySelector('#fallback').hidden = false;
}
</script>
```

`view.attachControls()` adds pointer, pinch, wheel, and keyboard controls. Pages may implement their own controls instead; call `view.draw({yaw, pitch, distance, progress, parts, colors, omit})` whenever the scene or canvas size changes. Pass `parts` for per-part progress and `colors` as 0xRRGGBB values keyed by part ID. If WebGL 2 is unavailable, show a C++ render of the same scene and keep the essential information accessible.

## Views and assets

The view names below only illustrate the format. Replace them with the views the design needs. Color keys match part IDs in the source. Several subjects can share a scene as separate groups of geometry, with inactive ones hidden through `omit`.

`views.json`

```json
{
  "hero": {"size":[1024,1024],"distance":4.2,"yaw":0.16},
  "side": {"size":[768,768],"distance":4.5,"yaw":1.57},
  "variant-b": {"size":[540,540],"distance":4.5,"colors":{"body":"#216353"}}
}
```

`engine/render.cpp` computes projection, visibility, lighting, shadows, antialiasing, color, and alpha for every pixel. `native.py` only packages the result as PNG. Use the included engine as a starting point and extend the renderers for specialized materials. Use `generated/hero.png` as the fallback image, and link each rendered view by its path, for example `<img data-saql-view="side" src="generated/side.png" alt="...">`.

## Local checks

Work in a clean project folder and run these commands from the project root. Save inspection screenshots outside the folder. The skill does not need to be installed. You need Python 3 and a C++17 compiler on a little-endian machine. Automated browser checks need Playwright and a suitable browser.

- `python3 build.py` rebuilds the scene and renders the still images locally. It writes `generated/build.json` with file hashes and build settings.
- `python3 audit.py` checks the hashes and scans the project for images outside the build record. Use inline SVG only for simple path-based interface icons. A deliverable of still images only does not need an HTML page.
- `python3 verify.py` starts from `index.html` without a deep link and checks the 3D canvas at widths of 1440 and 390. It then exercises controls marked with `data-saql-control`, orbit on a canvas marked `data-saql-orbit`, or the steps in an optional `journey.json`. Set the browser channel with `SAQL_BROWSER`. Never include a real payment, submission, or destructive confirmation in a test journey.

`journey.json` describes the actual interface. Change the selectors and names to fit the project. Any stage names are allowed.

```json
[
  {"stage":"side view","click":"#side","changes":true},
  {"stage":"variant","select":{"selector":"#variant","value":"b"},"changes":true},
  {"stage":"preview","items":["side"]}
]
```

Omit `click` when the elements are already visible. If automated checks are unavailable, document the manual checks and their limits. Do not change the verification entry page to avoid a failure on the first screen. These checks do not monitor external tool calls and do not prove design quality.
