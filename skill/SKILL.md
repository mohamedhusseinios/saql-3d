---
name: saql-3d-design
description: >-
  Use when the user wants to create, modify, or render any code-driven 3D design—such as a standalone object, sculpture, architectural or interior model, mechanical part, animated assembly, educational model, interactive configurator, or web 3D scene—with C++17, WebGL 2, and native C++ PNG rendering.
---

# Saql 3D Design

Create any 3D design entirely through code. Build geometry and materials procedurally in C++17, display the same mesh interactively with WebGL 2, and render every still image with the native C++ renderer.

## Core rendering rule

Use C++ for every rendered asset, from the first screen to the last. Do not call or delegate to AI image generators or AI image-editing tools, including for experiments, planning, previews, or temporary assets.

- This covers the live scene, backgrounds, hero sections, alternate views, material and color variants, thumbnails, annotations that depict the scene, and loading or fallback states. A 3D model on a separate page does not satisfy the requirement for the rest of the project.
- Use the same C++ geometry for live WebGL 2 interaction and still renders. Create text, layout, gradients, shadows, and simple interface icons in code. Do not import ready-made images or hide them in textures, SVG, or embedded data.
- Start with one polished model and derive variants by changing geometry, materials, camera, or composition. Build distinct geometry for distinct subjects. Missing assets, a large scene, or limited time are not reasons to change the rendering method.
- When delegating visual work, include this requirement in every task: all scenes must be rendered exclusively by C++, with no generated or imported images. Request the source and scene settings, and inspect the result before integrating it.
- If the build fails, fix the pipeline or deliver the source and whatever was tested, explaining the blocker. Do not fall back to an image generator.

## 1. Understand the requested design

Determine the subject, purpose, audience, and deliverable. If the user only asks for analysis, stop at analysis. For an existing project, preserve its identity, behavior, and parts the user likes unless they ask to change them.

Adapt the interface to the requested experience. Do not assume a store, catalog, product listing, prices, cart, or checkout. Add commerce features only when the user explicitly requests them.

List every place that needs a visual asset and decide how the scene will produce it. Define what the viewer should understand or do: inspect a form, explore a space, compare configurations, follow a mechanism, or learn a concept. Choose interactions that reveal something meaningful, and label approximations or simulated behavior when relevant.

## 2. Set up the working project

Read [the engine guide](references/engine-guide.md). Copy the scripts and engine from this skill's directory into a clean working project. Replace `SKILL_DIR` with the actual skill directory:

```sh
mkdir -p my-3d-project
cd my-3d-project
cp "$SKILL_DIR"/*.py .
cp -R "$SKILL_DIR"/engine ./engine
```

If this skill is installed with the scripts under `scripts/` and the engine under `assets/engine/`, copy from those folders instead. The engine may instead be copied to `./assets/engine/`, and the scripts may remain in the project's `./scripts/` folder. The build supports either layout. Do not edit or build inside the installed skill directory. When updating an existing project, avoid overwriting its customized engine without reviewing the differences.

## 3. Build the first scene

1. Create `scene.cpp` with `#include "saql.hpp"` and `void buildScene(saql::Scene& s)`. Legacy `product.cpp` files defining `void product(saql::Scene& s)` still work.
2. Construct the subject from parametric patches using `s.patch(...)`. Use consistent units, axes, and pivots. Y is up, and the camera looks toward the origin.
3. Create `views.json` with a primary `hero` view and any additional angles, cutaways, motion states, or variants needed. A single view is sufficient for a static design.
4. Run `python3 build.py`. Open the generated PNG and confirm that the form is correct before adding detail.

Keep names, descriptions, measurements, and other labels as interface data, separate from the rendered geometry.

## 4. Create the requested deliverable

Choose the workflow that matches the request:

- **Standalone 3D object, sculpture, or still renders:** Focus on silhouette, proportions, and materials. Provide a full-page interactive viewer with orbit, zoom, and reset, or deliver only the C++ PNG renders if the user wants still images.
- **Interactive configurator:** Store each option in one record containing its identity, geometry visibility, colors, materials, rendered images, and description. Update the live scene, labels, and previews together from that record. Change one factor at a time when comparing, preserve the camera angle, and ignore stale asynchronous updates.
- **Animated or articulated model:** Define separate parts with pivots at actual joints. Use `travel` and `angle` for translation and rotation, and control each part with `progress` or `parts`. Add play/pause, a timeline or slider, and reset as appropriate. Show the complete subject first, then reveal its mechanism.
- **Architectural, interior, or industrial scene:** Establish a consistent scale and organize the model into floors, rooms, assemblies, or layers. Add camera presets, cutaways, exploded views, or layer toggles using `omit`. Leave enough space around the model for separated parts.
- **Educational or data model:** Map the underlying information to geometry consistently. Add accessible labels, legends, and step-by-step controls, and explain any changes in scale or abstraction.
- **Landing-page hero or web embed:** Fit the scene into the existing page and preserve its surrounding content. Give the canvas explicit dimensions, use a C++-rendered fallback, and avoid trapping page scrolling. Use `wheel: "modifier"` or disable wheel zoom in embeds. Initialize lazily when the scene is below the fold, pause when off screen, and call `dispose()` when removing the component.
- **Store, only if requested:** Use the same scene for product details, variants, catalog images, and cart thumbnails. Keep item data as the single source for selections, quantities, and totals. Preserve existing purchasing behavior, make simulated checkout clear, and never perform a real payment or submission without explicit authorization.

## 5. Compose and implement the interface

- Derive the layout from the subject's shape and use. For a new interface, compare two simple layouts and choose the one that best shows the form, motion, and controls on desktop and mobile.
- Make the live scene visible when the page opens, unless it is an embed intentionally placed further down the page. Use C++ renders for thumbnails and fallbacks.
- Establish a clear reading hierarchy. For Arabic, use `lang="ar"`, `dir="rtl"`, and a readable font. On mobile, place controls within easy reach without covering the subject.
- Name the subject and the selected option. Mark selected controls clearly and maintain readable contrast. Remove decoration that competes with the scene.
- Use the optional `view.attachControls()` helper or implement equivalent controls. Support mouse, touch, and keyboard. Distinguish clicks from drags, and give manual interaction priority over automatic rotation.
- Label controls for screen readers and show keyboard focus. Keep viewer keyboard shortcuts scoped to the focused canvas.
- If motion is used, make it controllable and reversible. Keep connected parts attached throughout movement and check surfaces from the side and back. With `prefers-reduced-motion`, start from a stable state and allow changes without automatic animation. Play sound only after an explicit user action.
- Redraw on changes and resize. Stop rendering when idle or off screen. If WebGL 2 fails, display a C++ render of the same scene.

## 6. Polish the visuals

Read [the studio polish guide](references/studio-polish.md) when refining the scene or diagnosing a visual problem.

1. Compare the same camera, variant, size, and animation time before and after changes, including a side view.
2. Check the silhouette with a neutral material. Fix intersections, gaps, floating details, and unsuitable edge bevels.
3. Use a broad key light, softer fill, and a restrained rim light. Preserve detail in highlights and shadows.
4. Give each material a distinct color, roughness, highlight, and detail scale.
5. Add contact shadows and keep objects visually grounded.
6. Regenerate all still images from the final scene and check performance during interaction.

## 7. Verify and deliver

```sh
python3 build.py
python3 audit.py
python3 verify.py
```

Mark interactive controls with `data-saql-control`, and mark a canvas that supports orbit and keyboard rotation with `data-saql-orbit`, or describe custom interactions in an optional `journey.json`. For still-image-only deliverables, run the build and audit and inspect the PNGs.

Check desktop and mobile layouts, keyboard access, reduced motion, and the WebGL fallback. Exercise every relevant view, variant, and motion state, including rapid changes and interruptions. Start from the normal entry page. Save test screenshots outside the project.

If a video is requested, record the actual interaction with enough time to read the interface, and check image, timing, and sound.

Deliver the source, build command, generated assets, and actual verification results. A successful C++ build or a single visible canvas is not enough to prove the whole experience works. State any limitations or checks that could not be run.
