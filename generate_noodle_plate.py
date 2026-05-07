#!/usr/bin/env python3
"""
Generate an OBJ file for a bracket that holds a squished pool noodle in a gap.

The piece has three parts:
  1. D-shaped plate  – covers the noodle's front face
                       (elliptical right side, flat left side)
  2. Center peg      – fits into the noodle's center hole
  3. Mounting tab     – bends 90° from the flat edge to lay against
                       the left wall; sized for a large Command Strip

Adjust the PARAMETERS section to match your actual noodle / gap / strip.
"""

import math

# === PARAMETERS ==========================================================
NOMINAL_OD_MM      = 65.0     # Nominal outer diameter of pool noodle (mm)
GAP_WIDTH_MM       = 50.0     # Width of the gap the noodle is squished into
HOLE_FRACTION      = 0.25     # Center-hole dia as a fraction of nominal OD
PLATE_THICKNESS    = 2.0      # Plate / tab wall thickness (mm)
POISSON_RATIO      = 0.10     # EPE foam Poisson's ratio (0.0–0.15 typical)

PEG_PROTRUSION     = 5.0      # How far the peg sticks out behind the plate
PEG_CLEARANCE      = 0.3      # Clearance subtracted from peg radius (mm)

# Large 3M Command Strip dimensions (adhesive area)
CMD_STRIP_LENGTH   = 76.0     # Length of strip (mm) – sets tab height
CMD_STRIP_WIDTH    = 19.0     # Width of strip (mm)  – sets tab depth

N_SEG              = 64       # Segments for curved sections
OUTPUT_FILE        = "pool_noodle_plate.obj"
# =========================================================================

# ---------- derived geometry ---------------------------------------------
nominal_r = NOMINAL_OD_MM / 2.0
hole_r    = (NOMINAL_OD_MM * HOLE_FRACTION) / 2.0

compress = GAP_WIDTH_MM / NOMINAL_OD_MM
expand   = compress ** (-POISSON_RATIO)

# Outer ellipse semi-axes  (x = constrained width, y = free height)
outer_a = GAP_WIDTH_MM / 2.0                # 25.0 mm
outer_b = nominal_r * expand                # ~33.4 mm

# Squished hole semi-axes
hole_a = hole_r * compress                  # ~6.25 mm
hole_b = hole_r * expand                    # ~8.34 mm

# Peg semi-axes (slightly smaller to fit)
peg_a = hole_a - PEG_CLEARANCE
peg_b = hole_b - PEG_CLEARANCE

# Flat-edge height = squished width (the "smaller side")
half_flat = GAP_WIDTH_MM / 2.0              # 25.0 mm

# x-coordinate where the ellipse reaches y = ±half_flat
# From  (x/outer_a)^2 + (half_flat/outer_b)^2 = 1
x_junc = -outer_a * math.sqrt(1.0 - (half_flat / outer_b) ** 2)

# z-coordinates
z_front = PLATE_THICKNESS                   # plate front face
z_back  = 0.0                               # plate back face
z_peg   = -PEG_PROTRUSION                   # peg tip
z_tab   = -(CMD_STRIP_WIDTH)                # tab bottom (backward along wall)

# Tab y-extent  (centered, extends past the plate for command-strip area)
tab_half_y = CMD_STRIP_LENGTH / 2.0         # ±38 mm

print("=== Pool-Noodle Bracket ===")
print(f"Outer ellipse      : {outer_a*2:.1f} x {outer_b*2:.1f} mm")
print(f"Squished hole      : {hole_a*2:.1f} x {hole_b*2:.1f} mm")
print(f"Peg (with clearance): {peg_a*2:.1f} x {peg_b*2:.1f} mm  × {PEG_PROTRUSION} mm deep")
print(f"Flat edge at x={-outer_a:.1f}, height={half_flat*2:.1f} mm")
print(f"  junction x = {x_junc:.2f} mm")
print(f"Tab: {CMD_STRIP_LENGTH:.0f} × {CMD_STRIP_WIDTH:.0f} mm, {PLATE_THICKNESS:.1f} mm thick")
print(f"  extends from z=0 to z={z_tab:.1f}")
print()

# ---------- mesh helpers -------------------------------------------------
verts = []          # (x, y, z)
faces = []          # tuples of 1-based indices

def V(x, y, z):
    """Add a vertex, return its 1-based index."""
    verts.append((x, y, z))
    return len(verts)

def quad(a, b, c, d):
    """Add a quad face (CCW winding for outward normal)."""
    faces.append((a, b, c, d))

def tri(a, b, c):
    faces.append((a, b, c))

# ---------- 1. D-shaped plate -------------------------------------------
# Build the outline as a list of (x, y) points, CCW when viewed from +z.
#
# Shape:  flat left edge → bottom-left corner → bottom straight →
#         elliptical arc (right side) → top straight → top-left corner → down
#
outline = []

# Left flat edge: from bottom-left going up  (we'll start at bottom-left)
outline.append((-outer_a, -half_flat))       # bottom-left corner

# Bottom straight edge to the ellipse junction
outline.append((x_junc, -half_flat))

# Elliptical arc from bottom junction → right → top junction
# Parametric angle at the junctions:
theta_bot = math.atan2(-half_flat, x_junc)   # negative angle (≈ −56.5°)
theta_top = math.atan2( half_flat, x_junc)   # positive angle (≈ +56.5°)
# We need the arc going the "long way" through θ=0 (rightmost point).
# Go from theta_bot upward (increasing θ through −90°→0°→+90°) to theta_top.
# But theta_bot is negative (about −2.15 rad) and theta_top is positive
# (about +2.15 rad).  Walking from theta_bot to theta_top with increasing θ
# covers the RIGHT side of the ellipse — exactly what we want.

# However: the parametric ellipse is (outer_a·cos θ, outer_b·sin θ).
# We need θ values such that  outer_a·cos θ = x_junc  and  outer_b·sin θ = ±half_flat.
# Solve for θ:
theta_bot_e = math.atan2(-half_flat / outer_b, x_junc / outer_a)
theta_top_e = math.atan2( half_flat / outer_b, x_junc / outer_a)

# Make sure we sweep through the right side (θ near 0).
# theta_bot_e should be negative, theta_top_e positive.
n_arc = N_SEG  # points along the arc (excluding endpoints already added)
for i in range(1, n_arc):
    t = theta_bot_e + (theta_top_e - theta_bot_e) * i / n_arc
    outline.append((outer_a * math.cos(t), outer_b * math.sin(t)))

# Top straight edge from ellipse junction to top-left corner
outline.append((x_junc,   half_flat))
outline.append((-outer_a,  half_flat))        # top-left corner

n_outline = len(outline)

# Create front and back rings of the plate
front_ring = []   # 1-based vertex indices
back_ring  = []
for (px, py) in outline:
    front_ring.append(V(px, py, z_front))
    back_ring.append( V(px, py, z_back))

# Front face (CCW from +z)  — fan triangulation from centroid
cx = sum(p[0] for p in outline) / n_outline
cy = sum(p[1] for p in outline) / n_outline
fc = V(cx, cy, z_front)
for i in range(n_outline):
    j = (i + 1) % n_outline
    tri(fc, front_ring[i], front_ring[j])

# Back face (CW from +z = CCW from −z)
bc = V(cx, cy, z_back)
for i in range(n_outline):
    j = (i + 1) % n_outline
    tri(bc, back_ring[j], back_ring[i])

# Side walls
for i in range(n_outline):
    j = (i + 1) % n_outline
    quad(front_ring[i], front_ring[j], back_ring[j], back_ring[i])

# ---------- 2. Center peg -----------------------------------------------
# Elliptical cylinder from z_back to z_peg, slight overlap into the plate
peg_z_top = z_back + 0.2   # 0.2 mm overlap into plate body for watertight union
peg_z_bot = z_peg

peg_top_ring = []
peg_bot_ring = []
for i in range(N_SEG):
    t = 2.0 * math.pi * i / N_SEG
    px = peg_a * math.cos(t)
    py = peg_b * math.sin(t)
    peg_top_ring.append(V(px, py, peg_z_top))
    peg_bot_ring.append(V(px, py, peg_z_bot))

# Peg side wall
for i in range(N_SEG):
    j = (i + 1) % N_SEG
    quad(peg_top_ring[i], peg_top_ring[j], peg_bot_ring[j], peg_bot_ring[i])

# Peg top cap (faces +z, into the plate — will be hidden inside the plate)
peg_tc = V(0, 0, peg_z_top)
for i in range(N_SEG):
    j = (i + 1) % N_SEG
    tri(peg_tc, peg_top_ring[i], peg_top_ring[j])

# Peg bottom cap (faces −z, the exposed tip)
peg_bc = V(0, 0, peg_z_bot)
for i in range(N_SEG):
    j = (i + 1) % N_SEG
    tri(peg_bc, peg_bot_ring[j], peg_bot_ring[i])

# ---------- 3. Mounting tab (90° bend to the left wall) -----------------
# The tab is a flat rectangular plate perpendicular to the main plate.
# It lays against the left wall (the yz-plane at x = −outer_a).
#
#   x:  −outer_a − PLATE_THICKNESS  to  −outer_a  (thickness toward the wall)
#   y:  −tab_half_y  to  +tab_half_y
#   z:  z_front  to  z_tab   (from the plate front face backward along the wall)
#
# The face at x = −outer_a (the "inner" face) presses against / commands-strips
# to the wall.  An overlap of 0.2 mm into the plate ensures a watertight union.

tx_inner = -outer_a                          # against the wall
tx_outer = -outer_a - PLATE_THICKNESS        # away from wall
ty_lo    = -tab_half_y
ty_hi    =  tab_half_y
tz_front = z_front                           # flush with plate front
tz_back  = z_tab                             # backward along wall

# Overlap: extend tab slightly into the plate volume
# (the tab's front face at tz_front already aligns with plate front)
# We also extend the tab's inner-x face 0.2 mm into the plate:
tx_inner_overlap = tx_inner + 0.2

# 8 corner vertices of the tab box
#   naming:  t{inner/outer}{lo/hi}{front/back}
tif = V(tx_inner_overlap, ty_lo, tz_front)   # inner-lo-front  [0]
tof = V(tx_outer,         ty_lo, tz_front)   # outer-lo-front  [1]
tob = V(tx_outer,         ty_lo, tz_back)    # outer-lo-back   [2]
tib = V(tx_inner_overlap, ty_lo, tz_back)    # inner-lo-back   [3]

Tif = V(tx_inner_overlap, ty_hi, tz_front)   # inner-hi-front  [4]
Tof = V(tx_outer,         ty_hi, tz_front)   # outer-hi-front  [5]
Tob = V(tx_outer,         ty_hi, tz_back)    # outer-hi-back   [6]
Tib = V(tx_inner_overlap, ty_hi, tz_back)    # inner-hi-back   [7]

# 6 faces of the tab box (outward normals)
quad(Tif, Tof, tof, tif)   # bottom (y = lo) — actually front (z = tz_front)
# Let me just do them systematically:

# Front face (z = tz_front, normal +z)
quad(tif, tof, Tof, Tif)
# Back face (z = tz_back, normal −z)
quad(Tib, Tob, tob, tib)
# Outer face (x = tx_outer, normal −x)  — faces away from the wall
quad(tof, tob, Tob, Tof)
# Inner face (x = tx_inner_overlap, normal +x) — faces the wall / into plate
quad(Tif, Tib, tib, tif)
# Top face (y = ty_hi, normal +y)
quad(Tif, Tof, Tob, Tib)
# Bottom face (y = ty_lo, normal −y)
quad(tib, tob, tof, tif)

# ---------- write OBJ ----------------------------------------------------
with open(OUTPUT_FILE, "w") as f:
    f.write("# Pool-noodle gap bracket\n")
    f.write(f"# Outer ellipse : {outer_a*2:.1f} x {outer_b*2:.1f} mm\n")
    f.write(f"# Peg           : {peg_a*2:.1f} x {peg_b*2:.1f} mm, {PEG_PROTRUSION:.1f} mm deep\n")
    f.write(f"# Tab           : {CMD_STRIP_LENGTH:.0f} x {CMD_STRIP_WIDTH:.0f} mm\n")
    f.write(f"# Plate thick   : {PLATE_THICKNESS:.1f} mm\n")
    f.write("# Units: millimeters\n\n")

    for v in verts:
        f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
    f.write("\n")
    for face in faces:
        f.write("f " + " ".join(str(vi) for vi in face) + "\n")

print(f"Wrote {OUTPUT_FILE}:  {len(verts)} vertices, {len(faces)} faces")
