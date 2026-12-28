---
name: saql-3d-design
description: >-
  Use when the user wants to create, modify, or render any code-driven 3D design—such as a standalone object, sculpture, architectural or interior model, mechanical part, animated assembly, educational model, interactive configurator, or web 3D scene—with C++17, WebGL 2, and native C++ PNG rendering.
---

# Saql 3D Design

Create any 3D design entirely through code: a standalone object, sculpture, architectural or interior model, mechanical part, animated assembly, educational model, interactive configurator, web 3D scene, or a store only when one is requested. Do not assume commerce features such as catalogs, prices, carts, or checkout.

**Core rule:** use C++ for every rendered asset, from the first screen to the last. Do not call or delegate to AI image generators or AI image-editing tools, including for experiments, planning, previews, or temporary assets. Build geometry and materials procedurally in C++17, use the same mesh in WebGL 2 for live interaction, and render every still image with the native C++ renderer. Do not import ready-made images or hide them in textures, SVG, or embedded data.

## Workflow

1. Understand the requested design: subject, purpose, audience, and deliverable. If the user only asks for analysis, stop at analysis. List every place that needs a visual asset and decide how the scene will produce it.
2. Copy the skill's scripts (`*.py`) and `engine/` into a clean working project. See [the engine guide](../../../references/engine-guide.md).
3. Create `scene.cpp` with `#include "saql.hpp"` and `void buildScene(saql::Scene& s)`. Legacy `product.cpp` files defining `void product(saql::Scene& s)` still work. Define views in `views.json`, run `python3 build.py`, and inspect the generated PNG before adding detail.
4. Build the deliverable that matches the request, compose the interface around the subject, and polish lighting, materials, and contact shadows.
5. Verify with `python3 build.py`, `python3 audit.py`, and `python3 verify.py`. Check desktop and mobile layouts, keyboard access, reduced motion, and the WebGL fallback. Deliver the source, build command, generated assets, and actual verification results.

Follow [the full design and interaction instructions](../../../SKILL.md) and [the engine guide](../../../references/engine-guide.md).
