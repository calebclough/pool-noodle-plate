# PoolNoodlePlate

A Python script that generates a parametric 3D-printable bracket for securing a pool noodle inside a gap. Outputs a ready-to-slice `.obj` file.

## The Problem

A standard pool noodle is ~65 mm in diameter but many gaps (door frames, shelving channels, etc.) are narrower. When you squish a noodle into a tight gap, it deforms — the cross-section goes from circular to elliptical. A flat plate cut for a round noodle won't fit a squished one. This script calculates the correct deformed geometry and generates a bracket with three parts that work together to hold the noodle securely without adhesive on the noodle itself.

## Bracket Design

1. **D-shaped plate** — An elliptical plate that matches the squished noodle's deformed cross-section. The right side follows an elliptical arc; the left side is flat where it meets the wall.
2. **Center peg** — An elliptical cylinder that protrudes from the back of the plate and presses into the noodle's center hole to prevent rotation or sliding.
3. **Mounting tab** — A 90° flange extending from the flat edge, sized to fit a large 3M Command Strip (76 × 19 mm by default) so the whole assembly mounts to the wall without screws.

## Deformation Model

The script accounts for foam compression using a Poisson's ratio model. When the noodle is squeezed to `GAP_WIDTH` in x, it expands in y by:

```
expand = (GAP_WIDTH / NOMINAL_OD) ^ (−POISSON_RATIO)
```

EPE foam has a Poisson's ratio of roughly 0.0–0.15; the default is 0.10. The resulting outer and hole ellipses are computed from these scale factors, and the peg is given a small clearance (default 0.3 mm) so it seats without force.

## Usage

```bash
python3 generate_noodle_plate.py
```

Adjust the parameters at the top of the file to match your noodle and gap:

```python
NOMINAL_OD_MM   = 65.0   # Noodle outer diameter
GAP_WIDTH_MM    = 50.0   # Width of the gap it's squished into
HOLE_FRACTION   = 0.25   # Center hole as a fraction of outer diameter
PLATE_THICKNESS = 2.0    # Wall thickness (mm)
POISSON_RATIO   = 0.10   # EPE foam compressibility
PEG_PROTRUSION  = 5.0    # How far the peg sticks into the noodle (mm)
CMD_STRIP_LENGTH = 76.0  # Command Strip length → sets tab height
CMD_STRIP_WIDTH  = 19.0  # Command Strip width  → sets tab depth
```

The script prints a summary of computed dimensions and writes `pool_noodle_plate.obj`.

## Output

The `.obj` file uses millimeter units and is ready to import into any slicer (PrusaSlicer, Bambu Studio, Cura, etc.). Print in PETG or PLA at 0.2 mm layer height; no supports needed if oriented with the plate face-down.

## Requirements

- Python 3.6+
- No external dependencies (uses only `math` from the standard library)
