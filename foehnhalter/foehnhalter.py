"""Föhnhalter (Design-Version): Ring mit schlankem Hals und schildförmiger Wandplatte.
Föhn wird mit der Düse nach unten von oben durchgesteckt und hängt mit dem
Griffansatz auf dem Ring.

Koordinaten (= Druckausrichtung): x quer, y von der Wand weg, z nach oben.
Ring und Plattenunterkante stehen auf dem Druckbett. Plattenflanken < 45° -> keine Stützen."""
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection

SEG = 96
# ---- Parameter (mm) ----
HOLE_SPACING = 58.0   # Dübelloch-Abstand (gemessen ca. 58, Langloch gleicht +-3 aus)
SLOT_TRAVEL  = 6.0
SCREW_D, HEAD_D = 4.5, 9.5
HOLE_Z       = 52.0   # Höhe der Dübellöcher über Unterkante
PLATE_T      = 6.0
EDGE_R       = 2.5    # Kantenrundung der Platte
TOP_HALF_W   = 44.0   # halbe Breite oben
TOP_R        = 12.0   # Radius der oberen Ecken
BOT_R        = 14.0   # Radius der unteren Spitze
RING_D       = 70.0   # Innen-Ø
RING_WALL    = 4.5
RING_H       = 20.0
RING_GAP     = 6.0    # Abstand Ring - Platte

def torus_y(R, r, x, z, y=PLATE_T/2):
    t = Manifold.revolve(CrossSection.circle(r, 32).translate((R, 0)), SEG)   # Achse z
    return t.rotate((90, 0, 0)).translate((x, y, z))                          # Achse y

# Wandplatte: Hülle aus zwei oberen Ecken und unterer Rundung -> Schild
yc = PLATE_T/2; rr = PLATE_T/2   # Kantenrundung = halbe Dicke (voll gerundete Kante)
plate = Manifold.batch_hull([
    torus_y(TOP_R-rr, rr, -(TOP_HALF_W-TOP_R), HOLE_Z),
    torus_y(TOP_R-rr, rr,  (TOP_HALF_W-TOP_R), HOLE_Z),
    torus_y(BOT_R-rr, rr, 0, BOT_R),
])

# Ring mit gerundetem Querschnitt (Rotationskörper)
ri = RING_D/2; ro = ri+RING_WALL
y0 = PLATE_T + RING_GAP + ro
prof = CrossSection.batch_hull([
    CrossSection.circle(RING_WALL/2, 32).translate((ri+RING_WALL/2, RING_WALL/2)),
    CrossSection.circle(RING_WALL/2, 32).translate((ri+RING_WALL/2, RING_H-RING_WALL/2)),
])
ring = Manifold.revolve(prof, 160).translate((0, y0, 0))

# Hals: weicher Übergang von der Platte zur Ringrückseite
def sph(x, y, z, r=4.0): return Manifold.sphere(r, 32).translate((x, y, z))
yb = y0 - ri - RING_WALL/2   # Mitte der Ringwand hinten
neck = Manifold.batch_hull([
    sph(-12, rr, 4), sph(12, rr, 4), sph(-9, rr, 34), sph(9, rr, 34),
    sph(-17, yb, 4, 2.25), sph(17, yb, 4, 2.25),
    sph(-15, yb, RING_H-2.25, 2.25), sph(15, yb, RING_H-2.25, 2.25),
])
body = Manifold.batch_boolean([plate, ring, neck], 0)   # 0 = add (union)
bore = Manifold.cylinder(RING_H+10, ri, ri, 160).translate((0, y0, -5))
body = body - bore

# Langlöcher mit Senkung (Schraube von vorne)
cuts = []
for sx in (-1, 1):
    a = Manifold.cylinder(PLATE_T*3, SCREW_D/2, SCREW_D/2, 32)
    cone = Manifold.cylinder(HEAD_D/2-SCREW_D/2+0.01, SCREW_D/2, HEAD_D/2, 32)
    head = Manifold.cylinder(2.0, HEAD_D/2, HEAD_D/2, 32)
    one = Manifold.batch_boolean([a.translate((0, 0, -PLATE_T)),
                                  cone.translate((0, 0, PLATE_T-(HEAD_D/2-SCREW_D/2))),
                                  head.translate((0, 0, PLATE_T))], 0)
    one = one.rotate((-90, 0, 0))   # Achse z -> y
    for dx in np.linspace(-SLOT_TRAVEL/2, SLOT_TRAVEL/2, 9):
        cuts.append(one.translate((sx*HOLE_SPACING/2+dx, 0, HOLE_Z)))
body = body - Manifold.batch_boolean(cuts, 0)

# Unterseite plan machen (Druckbett)
body = body.translate((0, 0, -0.6)).trim_by_plane((0, 0, 1), 0.0)

mesh = body.to_mesh()
tm = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
print('watertight', tm.is_watertight, 'volume cm3', round(tm.volume/1000, 1), 'bounds', tm.bounds.round(1).tolist())
print('Ring-Oberkante unter Dübelloch:', round(HOLE_Z-RING_H, 1), 'mm')
tm.export('/home/user/Labuhn/foehnhalter/foehnhalter.stl')
# Für render.py: y = oben, z = aus der Wand
r = tm.copy(); r.vertices = r.vertices[:, [0, 2, 1]]; r.invert()
r.export('/home/user/Labuhn/foehnhalter/foehnhalter_modell.stl')
