# rippM AI Tool — Photo-to-DXF Prototype Build Plan

## Goal
Turn the Photo-to-DXF concept into a concrete prototype that can prove whether the geometry pipeline is good enough to be useful.

## Prototype Success Criteria
The first prototype is successful if it can:
1. accept a single photo of a flat part
2. let the user manually calibrate scale
3. let the user manually define/correct the working plane
4. detect bolt holes with usable center coordinates
5. export a clean DXF with holes
6. optionally extract a basic outer perimeter contour
7. produce geometry close enough for templates/layout work

## Phase 0 — Repo / Project Structure
Use the existing rippM app as the shell, but isolate the image-processing logic cleanly.

### Suggested structure
```text
rippm/
  client/
    src/
      pages/
        ai-tools/
          photo-to-dxf.tsx
      components/
        photo-to-dxf/
          UploadPanel.tsx
          CalibrationCanvas.tsx
          DetectionReviewCanvas.tsx
          ExportPanel.tsx
  server/
    routes/
      ai-tools-photo-to-dxf.ts
    services/
      photo_to_dxf/
        __init__.py
        app.py
        calibration.py
        preprocessing.py
        hole_detection.py
        contour_detection.py
        coordinate_system.py
        dxf_export.py
        models.py
        quality_checks.py
        test_assets/
```

## Architecture Decision
### Frontend
Keep UI inside the main rippM frontend.

### Backend
Two realistic choices:

#### Option A — Python microservice (recommended)
- FastAPI service for image-processing endpoints
- called from the Node/Express backend or directly from the frontend through the app backend

#### Option B — invoke Python scripts from the main app backend
- faster to start
- uglier long-term

### Recommendation
Use a **small Python FastAPI service** even for the prototype. Cleaner and less cursed.

## Phase 1 — Milestone 1: Holes-Only Prototype
### Deliverable
Upload image → manual calibration → auto hole detection → export holes DXF

### Frontend tasks
- create Photo-to-DXF page in rippM AI Tools
- image upload component
- image preview canvas
- click-to-select calibration points
- known-distance input field
- button: `Run Detection`
- hole overlay preview
- simple export button

### Backend tasks
- image upload endpoint
- preprocessing pipeline
- manual two-point calibration conversion
- hole detection pipeline
- DXF generator for circles
- return hole geometry JSON

### API endpoints
#### `POST /api/ai-tools/photo-to-dxf/upload`
Input:
- image file

Output:
- image id
- image dimensions
- temporary URL/path reference

#### `POST /api/ai-tools/photo-to-dxf/detect-holes`
Input:
- image id
- calibration points
- known distance
- units

Output:
- detected holes
- confidence values
- preview overlay data

#### `POST /api/ai-tools/photo-to-dxf/export-dxf`
Input:
- accepted holes
- units
- origin info

Output:
- downloadable DXF

## Milestone 1 Geometry Logic
### Calibration
Use:
- point A
- point B
- real-world distance

Compute:
- pixels-per-unit
- unit scale factor

### Hole detection v1 algorithm
1. grayscale
2. Gaussian blur
3. Canny edge detection
4. Hough Circle Transform
5. contour extraction as fallback
6. merge nearby circle candidates
7. estimate center + diameter
8. assign confidence score

### Confidence scoring heuristic
Use a weighted score from:
- edge completeness
- circularity
- fit quality
- local contrast

## Milestone 1 Export
Export a DXF with:
- one layer: `HOLES`
- circles at detected centers
- optional point markers or center crosses later

## Phase 2 — Milestone 2: Perimeter Extraction
### Deliverable
Add outer perimeter contour extraction and include it in DXF export.

### Frontend tasks
- contour overlay visualization
- contour selection UI
- accept/reject perimeter

### Backend tasks
- contour extraction pipeline
- largest/likely contour selection
- contour simplification
- polyline DXF export

### Contour algorithm v1
1. corrected/preprocessed image
2. thresholding
3. contour detection
4. filter by area and closure
5. rank contours
6. simplify selected contour

### DXF layers for this milestone
- `HOLES`
- `OUTER`

## Phase 3 — Milestone 3: Review / Correction UI
### Deliverable
User can correct bad detections before export.

### Frontend tasks
- drag hole centers
- delete false holes
- add missing holes
- select contour
- edit contour vertices later if needed
- set origin point
- set X-axis direction

### Backend tasks
- accept user-corrected geometry payload
- normalize coordinates
- export final DXF from approved geometry

## Phase 4 — Milestone 4: Internal Cutouts
### Deliverable
Support inner cutouts/openings in the same DXF.

### Frontend tasks
- show multiple candidate contours
- let user mark contours as `inner` or reject them

### Backend tasks
- contour classification
- DXF export on `INNER` layer

## Data Contracts
### Hole payload
```json
{
  "id": "hole-1",
  "cx": 1.234,
  "cy": 2.345,
  "diameter": 0.312,
  "confidence": 0.91,
  "accepted": true,
  "source": "auto"
}
```

### Contour payload
```json
{
  "id": "contour-1",
  "points": [{"x":0,"y":0},{"x":1,"y":0}],
  "closed": true,
  "type": "outer",
  "confidence": 0.84,
  "accepted": true,
  "source": "auto"
}
```

## Coordinate System Plan
### v1
Let the user:
- click origin
- optionally define X-axis via second click

Then transform geometry so exported DXF is in normalized part coordinates.

## Test Plan
### Test parts
1. flat rectangular plate with known hole spacing
2. engine cover with asymmetrical bolt pattern
3. simple gasket-like shape with center opening
4. dark part on bright background
5. intentionally bad photo for rejection/quality testing

### Validation metrics
Measure:
- center-to-center error
- hole diameter error
- contour deviation from hand-traced reference
- export correctness (DXF opens cleanly)

### Initial tolerance goal
Prototype-grade, template-grade output. Not inspection-grade.

## Image Capture Instructions for Testing
For all prototype test images:
- use a contrasting background
- include ruler or known calibration distance in same plane
- keep camera as square to part as possible
- avoid glare and hard shadows
- make sure full part edge is visible

## AI Usage in Prototype
### Use AI for
- image quality feedback
- upload guidance
- confidence explanations
- recommending retakes

### Do not use AI for
- exact geometry extraction
- final measurement truth
- DXF generation

## Implementation Order (Exact)
### Week 1 / Sprint 1
- scaffold frontend page
- scaffold Python service
- file upload
- manual calibration UI
- detect holes endpoint
- DXF holes export

### Week 2 / Sprint 2
- contour extraction
- contour preview overlay
- outer perimeter export
- better review UI

### Week 3 / Sprint 3
- add/remove/edit holes
- origin selection
- normalized export
- internal cutout support if time allows

## Risks
### Technical risks
- bad photos produce garbage contours
- ruler/scale not in same plane ruins calibration
- shadows/glare break detection
- circle detection fails on dirty parts

### Product risks
- users expect metrology-grade output
- one-click automation may be less reliable than people hope

### Mitigation
- force review before export
- present confidence warnings
- give good upload instructions
- keep promise narrow and honest

## Nice-to-Have After Prototype
- saved projects
- SVG export
- measurement table export
- slots / oblong holes
- contour smoothing settings
- automatic image-quality scoring
- ArUco calibration markers

## Immediate Next Coding Task
Start with:
1. create the Photo-to-DXF page shell in rippM AI Tools
2. create Python FastAPI service folder
3. implement image upload + manual calibration
4. implement holes-only detection endpoint
5. implement holes-only DXF export

If that works, the project is real.
