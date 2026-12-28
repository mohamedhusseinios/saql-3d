# Saql 3D Design | C++ rendering only, for any 3D design

Create any 3D design entirely through code: a standalone object, sculpture, architectural or interior model, mechanical part, animated assembly, educational model, interactive configurator, web 3D scene, or a store only when one is requested. Do not assume commerce features such as catalogs, prices, carts, or checkout.

**Before choosing tools, commit to code-driven rendering for every scene. Do not use any tool, service, or model that generates or edits images, even for experiments or planning.**

Use C++ for every rendered asset, from the first screen to the last. Do not call or delegate to image generators. This applies to every page, including previews and temporary assets.

- **Scope** covers the live scene, backgrounds, hero sections, alternate views, material and color variants, thumbnails, annotations that depict the scene, and loading or fallback states. A 3D model on a separate page does not satisfy the requirement for the rest of the project.
- **Source** Build geometry and materials procedurally in C++, and render every still image with it. Use the same mesh in WebGL 2 for live interaction. Create text, layout, gradients, shadows, and simple interface icons in code. Do not import ready-made images or hide them in textures, SVG, or embedded data.
- **Missing assets** Start with one polished model. Derive real variants by changing geometry, materials, camera, or composition. Build distinct geometry for distinct subjects. Missing assets, a large scene, or limited time are not reasons to change the rendering method.
- **Delegated work** Include the requirement "every scene must be rendered exclusively by C++; no generated or imported images" in every visual task, and ask for the source and scene settings. Inspect what you receive before integrating it.
- **If blocked** Fix the build pipeline, or deliver the source and whatever was tested and explain the blocker. Do not fall back to an image generator.

Start by reading [the skill](SKILL.md) and [the engine guide](references/engine-guide.md) before any visual work.
