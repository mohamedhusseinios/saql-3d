# Studio polish for any 3D scene

## Work from a controlled view

Decide what the viewer should notice first: a silhouette, a spatial relationship, a mechanism, a material, or a piece of information. Fix the variant, camera angle, distance, background, and animation time. Keep reference renders of the complete scene, the start of any separation or movement, the maximum extent, and the final state. Try different background brightness before changing a material's color. Change one factor at a time and compare at the actual display size.

## Order of work

1. **Check form.** Inspect the silhouette with a neutral gray material. Move a broad light across edges; if a highlight breaks along an unintended seam, check surface directions and matching vertices. Place each pivot at the real attachment point.
2. **Separate lighting from color.** Work in linear space and convert to display space once. Keep base color separate from roughness and normal information. Watch for lost detail in highly saturated colors.
3. **Light the volume.** Start with a broad key light from above and to one side. Direct its reflection away from labels and important details. Gradually add fill until the dark side is readable while volume remains clear. Use a limited rim light when the subject blends into the background. Check both sides so the rim does not look like a drawn white line.
4. **Ground the scene.** Distinguish contact areas that change from areas that are always occluded. Precompute fine ambient occlusion when useful, and use dynamic shadows for changing relationships. Do not bake the shadow of a lid into a container if the lid will lift. Adjust shadow-map bias gradually to avoid speckles or detached shadows.
5. **Add surface detail last.** Separate broad color variation from small bumps and signs of manufacturing or wear. Tie detail to object scale and object coordinates so it does not slide during rotation. Filter or reduce details smaller than a pixel to prevent shimmering.
6. **Render final images.** Export alternate views, thumbnails, and fallback images after the last geometry and material change. Use consistent angles and sizes for comparisons. Check edges on dark and light backgrounds, then rebuild any standalone deliverable or source package.

## Materials

| Material | What to look for | Problem to correct |
| --- | --- | --- |
| Polished or brushed metal | Environmental gradients along edges and a clear brushing direction | Flat white spots, or metal that looks like gray paint |
| Glass | Reflections that change with angle, visible thickness, readable contents | Edges disappearing during rotation, or the background uniformly tinting the contents |
| Liquid | Surface lagging behind the container, returning to level as waves settle, stable volume | Liquid rotating as a rigid block, passing through walls, or changing color abruptly |
| Fabric and leather | Broad highlights, correctly scaled grain or fibers, folds starting at tension points | Sliding painted folds or a wet-looking surface |
| Paper and thin panels | Visible thickness, folds, and edge shadows | Objects that look like flat layers or float apart |
| Wood, stone, concrete, plaster | Grain or aggregate at a believable scale, restrained variation | Repeating patterns or noisy surfaces that obscure the architecture |
| Organic surfaces, foliage, food | Varied but coherent color, natural irregularities, soft transitions | Uniform random noise or identical repeated elements |
| Sauces and creams | Continuous highlights following curvature, softer cream edges | Conical droplets, disconnected strands, or identical viscosity everywhere |

The default engine uses opaque materials. Treat glass, liquids, and other special effects as extensions, and state any approximation honestly.

## Subject-specific checks

- **Standalone objects and sculptures:** Check the front, sides, back, top, and underside. Make the silhouette readable from the primary view and keep secondary details subordinate.
- **Architecture and interiors:** Use consistent scale for doors, steps, furniture, and walls. Check wall thickness, floor contact, and intersections. Use cutaways or hidden roofs to reveal interiors, and keep circulation and spatial relationships legible.
- **Mechanical and industrial parts:** Align axes, fasteners, and mating surfaces. Show clearances without visible gaps at fixed joints. Keep exploded parts ordered along meaningful axes so the assembly remains understandable.
- **Educational and data models:** Make the visual encoding consistent. Use HTML or SVG labels and legends generated in code, preserve readable contrast, and distinguish illustrative scale from measured scale.
- **Landscapes and environments:** Establish foreground, middle ground, and background. Vary repeated geometry procedurally and reduce detail for distant elements.

## During motion

Anchor flexible elements in each part's local coordinates. Recompute connection points every frame and orient a tube or thread perpendicular to its path. Check the base from the side to avoid flattened ends.

Separate the motion of an object from the response of its material. Test a gentle gesture, a fast gesture, and a sudden stop. Follow the response until it settles, at different frame rates.

Test reversing before a movement finishes, switching rapidly between options, and moving the pointer away during a drag. The scene must settle on the user's latest choice. Keep any pointer-driven lighting subtle and independent of the camera angle chosen by the user. With reduced motion enabled, show the same stable states and allow immediate switching without automatic animation.

## Performance

Compare frame times during motion before and after polishing, on the same device. Watch the slowest frames during switching and first appearance as well as the average. A 60 fps target allows about 16.7 ms per frame; 30 fps allows about 33.3 ms. Test on the weakest available device and say when a test only emulated a phone screen.

If rendering is slow, identify the cost of geometry, shading, shadows, and resolution, and address the largest cost first. Reduce shadow samples or resolution during motion and restore quality at rest. Keep layout dimensions stable. Stop the render loop when idle or off screen, and do not let optional variants delay the first interaction.

Prioritize the details that serve the subject. An interior may depend on light and spatial depth, a machine on precise joints, and a glass object on reflections and readable labels.

## Delivery standard

Compare the original and revised scene at the same moment and size. Accept a change when the intended detail is clearer, the subject's identity remains intact, text and controls stay readable, and interaction is smooth without disappearing or intersecting parts. Record what was tested and what could not be tested. Do not claim real-device performance from a simulated screen size.
