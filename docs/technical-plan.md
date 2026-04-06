# rippM AI Tool — Photo-to-DXF Bolt Pattern & Gasket Extractor

## Objective
Build a tool inside rippM AI Tools that takes a photo of a flat mechanical part with a visible scale/reference, detects:
- bolt holes
- outer perimeter
- optional internal cutouts

…and outputs a DXF for:
- templates
- gaskets
- adapter plates
- fabrication layouts
- reverse engineering starting points

## Core Product Promise
Generate a **verified DXF** from a photo of a flat part using computer vision, calibration, and user confirmation.

## What it does NOT promise
- certified metrology
- one-click reverse engineering of arbitrary 3D parts
- guaranteed CAD-perfect geometry from bad photos
- automatic tolerance-grade production drawings

## v1 Scope
### Supported
- single image
- flat part
- one visible plane
- visible holes
- visible perimeter
- known scale in same plane
- user review/edit before export
- DXF export

### Not supported in v1
- 3D geometry
- hidden/occluded features
- curved surfaces
- multi-plane parts
- auto-detection from terrible photos
- threaded spec inference
- depth / thickness extraction

## System Architecture
### Frontend
React / TypeScript:
- image upload UI
- calibration UI
- annotation/correction canvas
- result preview
- export controls

### Backend
Python service:
- image processing
- contour extraction
- hole detection
- coordinate scaling
- DXF generation

## Recommended Tech Stack
### Frontend
- React
- TypeScript
- Konva.js or Fabric.js for annotation/canvas overlays
- Tailwind (if keeping consistent with rippM UI)
- React Query (optional)

### Backend
- Python 3
- FastAPI
- OpenCV
- NumPy
- SciPy
- ezdxf
- shapely (optional)

### Optional future tools
- scikit-image
- ArUco marker detection
- svgpathtools

## End-to-End Workflow
1. Upload image
2. Calibration setup
3. Detection run
4. Review/Edit
5. Export

## Calibration Strategy
### v1 options
- Manual distance calibration (user clicks two points and enters known distance)
- Plane correction points (user clicks 4 corners of the part plane)

### Why manual first
Auto ruler reading is sexy but flaky. Manual gets the tool shipped.

## Detection Pipeline
1. grayscale conversion
2. denoise / blur
3. contrast normalization
4. edge detection
5. contour detection
6. circle/ellipse detection
7. confidence scoring
8. preview overlay generation

## Hole Detection
Use a combination of:
- Hough Circle Transform
- contour extraction
- ellipse fitting
- circularity scoring

Output:
- center point
- radius/diameter
- confidence

## Perimeter Extraction
Use:
- edge detection
- contour extraction
- area filtering
- contour smoothing
- simplification via Douglas-Peucker
- optional spline fitting later

## Coordinate Workflow
1. Detect in corrected image space
2. Convert pixels to scaled coordinates
3. Apply chosen origin
4. Optionally rotate to user-chosen X-axis
5. Export normalized part coordinates

## DXF Generation
Use ezdxf.

### Entities
- circles for holes
- LWPOLYLINE for simplified contours
- optional splines later
- center marks later

### Layer structure
- HOLES
- OUTER
- INNER
- CENTERMARKS
- REFERENCE

## AI Integration Strategy
### Use AI for
- image quality review
- user guidance
- retake recommendations
- feature labeling/help
- confidence explanation

### Do NOT use AI for
- exact measurements
- final geometry
- hole center truth
- perimeter truth

AI is the assistant. CV/math is the machinist.

## Accuracy Positioning
Target:
- template-grade
- layout-grade
- prototype-grade

Not inspection-grade metrology.

## Failure Modes
- ruler not in same plane
- severe camera angle
- lens distortion
- shadowed edges
- glossy/oily surfaces
- false hole detections
- merged contours
- background clutter

## UX Requirements
### Upload guidance
Tell the user to:
- place the part on a contrasting background
- include scale in the same plane
- avoid steep camera angle
- fill most of the frame
- avoid glare
- keep all edges visible

### Review screen
The user must verify geometry before export.

## Development Phases
### Phase 1 — Technical proof of concept
- upload image
- manual calibration
- manual plane correction
- hole detection
- simple perimeter extraction
- DXF export

### Phase 2 — Internal rippM tool UI
- image overlay editor
- add/delete/move holes
- contour selection
- origin selection
- download DXF

### Phase 3 — Accuracy hardening
- confidence scoring
- retake recommendations
- image quality checks
- contour smoothing improvements
- better circle fitting

### Phase 4 — Feature expansion
- internal cutouts
- SVG export
- saved projects
- dimension annotations
- slots / elongated holes
- better calibration target support

## Suggested Initial Milestones
1. Single image → manually calibrated → detect circles → export holes DXF
2. Add outer perimeter extraction
3. Add user correction UI
4. Add internal cutouts

## Best Prototype Test Cases
1. simple rectangular plate with 4 holes
2. engine cover with asymmetrical bolt pattern
3. gasket-like part with outer perimeter + center opening
4. dark part on contrasting surface
5. deliberately bad image to test failure handling

## Product Placement
Start inside **rippM AI Tools**.

Possible future standalone app if the feature proves broadly useful for:
- machinists
- fabricators
- engine builders
- gasket/template users

## Recommended Build Order
1. backend proof-of-concept
2. manual calibration
3. hole detection
4. DXF hole export
5. perimeter extraction
6. correction UI
7. cutouts
8. AI image-quality assist
