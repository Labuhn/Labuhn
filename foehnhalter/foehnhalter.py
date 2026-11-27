"""Föhnhalter (Design-Version, aus einem Guss): Schildplatte, Hals und Ring
weich miteinander verschmolzen (Signed-Distance-Field mit Smooth-Union).
Föhn wird mit der Düse nach unten von oben durchgesteckt und hängt mit dem
Griffansatz auf dem Ring.

Koordinaten (= Druckausrichtung): x quer, y von der Wand weg, z nach oben.
Ring und Plattenspitze stehen auf dem Druckbett -> keine Stützen."""
import math, numpy as np, trimesh
from manifold3d import Manifold

# ---- Parameter (mm) ----
HOLE_SPACING = 58.0   # Dübelloch-Abstand (gemessen ca. 58, Langloch gleicht +-3 aus)
SLOT_TRAVEL  = 6.0
# Würth ASSY 4x35 Senkkopf (Art. 019004035, Würth-eShop): Kopf-Ø dh = 8 mm, Kopfhöhe k = 2,5 mm
SCREW_D      = 4.5    # Durchgang für 4-mm-Schraube
HEAD_D       = 8.0    # Kopfdurchmesser laut Würth
HEAD_K       = 2.5    # Kopfhöhe laut Würth
HEAD_CLEAR   = 0.4    # Luft am Kopf
SINK_EXTRA   = 0.2    # Kopf sitzt minimal tiefer -> sicher bündig
HOLE_Z       = 50.0   # Höhe der Dübellöcher über Unterkante
PLATE_T      = 6.5
SHIELD_R     = 12.0   # Rundung der Schildecken
RING_D       = 70.0   # Innen-Ø
RING_WALL    = 5.0
RING_H       = 22.0
RING_GAP     = 5.0    # Abstand Ring - Platte (wird durch die Verschmelzung gefüllt)
OPEN_W       = 62.0   # Öffnung seitlich (Föhn unten ca. 58-62 mm)
OPEN_SIDE    = 1      # +1 = Öffnung rechts (Griff zeigt nach links), -1 = links (von vorne gesehen)
BLEND        = 12.0   # Stärke der Verschmelzung (größer = weicher)
RES          = 0.7    # Auflösung (mm)

ri = RING_D/2; rc = ri + RING_WALL/2
y0 = PLATE_T + RING_GAP + ri + RING_WALL
# Schild: Dreieck der Eckmittelpunkte, um SHIELD_R aufgedickt
TRI = [(-(HOLE_SPACING/2+2), HOLE_Z), (HOLE_SPACING/2+2, HOLE_Z), (0.0, SHIELD_R)]

def smin(a, b, k):
    h = max(k-abs(a-b), 0.0)/k; return min(a, b) - h*h*k*0.25
def smax(a, b, k): return -smin(-a, -b, k)
def seg2(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay; t = max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-ax-t*dx, py-ay-t*dy)
def tri_sdf(px, py):
    d = min(seg2(px, py, *TRI[i], *TRI[(i+1) % 3]) for i in range(3))
    # innen/aussen
    c = [(TRI[(i+1)%3][0]-TRI[i][0])*(py-TRI[i][1])-(TRI[(i+1)%3][1]-TRI[i][1])*(px-TRI[i][0]) for i in range(3)]
    inside = all(v >= 0 for v in c) or all(v <= 0 for v in c)
    return -d if inside else d
def sdf(x, y, z):
    # Platte: gerundet extrudiertes Schild
    d2 = tri_sdf(x, z) - SHIELD_R
    rr = PLATE_T/2
    wx, wy = d2 + rr, abs(y-PLATE_T/2) - PLATE_T/2 + rr
    plate = min(max(wx, wy), 0.0) + math.hypot(max(wx, 0.0), max(wy, 0.0)) - rr
    # Ring: Rotationskörper mit kapselförmigem Querschnitt
    rho = math.hypot(x, y-y0)
    ring = seg2(rho, z, rc, RING_WALL/2, rc, RING_H-RING_WALL/2) - RING_WALL/2
    # Hals: Kapsel von Plattenmitte zur Ringrückseite
    yb = y0 - rc
    neck = seg3(x/1.5, y, z, 0, PLATE_T/2, 30, 0, yb, 9) - 7.0   # in x breiter gezogen
    d = smin(smin(plate, neck, BLEND), ring, BLEND*0.7)
    d = smax(d, ri - rho, 2.5)           # Bohrung für den Föhn
    # Seitliche Öffnung mit Einlauftrichter, Enden weich verrundet
    xs = x*OPEN_SIDE
    hw = OPEN_W/2 + 0.7*max(0.0, xs - 22.0)
    opening = max(10.0 - xs, abs(y-y0) - hw)
    d = smax(d, -opening, 3.0)
    d = max(d, -y)                       # Rückseite plan an der Wand
    return -d                             # manifold: positiv = innen
def seg3(px, py, pz, ax, ay, az, bx, by, bz):
    dx, dy, dz = bx-ax, by-ay, bz-az
    t = max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy+(pz-az)*dz)/(dx*dx+dy*dy+dz*dz)))
    return math.sqrt((px-ax-t*dx)**2+(py-ay-t*dy)**2+(pz-az-t*dz)**2)


bounds = [-60, -3, -3, 60, y0+ri+RING_WALL+3, HOLE_Z+SHIELD_R+3]
body = Manifold.level_set(sdf, bounds, RES)

# Langlöcher mit Senkung nach Würth-Kopfmaßen, Kegel endet genau an der Plattenvorderseite (y = PLATE_T)
cuts = []
D_TOP = HEAD_D + HEAD_CLEAR                         # Ø an der Oberfläche
SINK_H = HEAD_K + SINK_EXTRA                         # Tiefe = Kopfhöhe + 0,2 -> Kopf sitzt bündig
for sx in (-1, 1):
    ends = []
    for dx in (-SLOT_TRAVEL/2, SLOT_TRAVEL/2):
        shaft = Manifold.cylinder(PLATE_T+2, SCREW_D/2, SCREW_D/2, 48).translate((0, 0, -1))
        cone = Manifold.cylinder(SINK_H, SCREW_D/2, D_TOP/2, 64).translate((0, 0, PLATE_T-SINK_H))
        above = Manifold.cylinder(8.0, D_TOP/2, D_TOP/2, 64).translate((0, 0, PLATE_T))
        ends.append([m.rotate((-90, 0, 0)).translate((sx*HOLE_SPACING/2+dx, 0, HOLE_Z)) for m in (shaft, cone, above)])
    for k in range(3):
        cuts.append(Manifold.batch_hull([ends[0][k], ends[1][k]]))
body = body - Manifold.batch_boolean(cuts, 0)
body = body.translate((0, 0, -0.6)).trim_by_plane((0, 0, 1), 0.0)   # plane Auflage

mesh = body.to_mesh()
tm = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
print('watertight', tm.is_watertight, 'volume cm3', round(tm.volume/1000, 1), 'bounds', tm.bounds.round(1).tolist())
tm.export('/home/user/Labuhn/foehnhalter/foehnhalter.stl')
r = tm.copy(); r.vertices = r.vertices[:, [0, 2, 1]]; r.invert()   # für render.py: y oben
r.export('/home/user/Labuhn/foehnhalter/foehnhalter_modell.stl')
