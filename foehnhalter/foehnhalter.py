"""Föhnhalter, parametrisch. Föhn hängt mit der Düse nach unten.
Achsen: x = quer, y = nach oben, z = von der Wand weg.
Druckausrichtung: Rückseite (z=0) auf das Druckbett -> keine Stützen nötig.

Einsetzen: Föhn oben leicht nach vorne kippen, Düse von oben in den
geschlossenen unteren Becher stellen, dann oben in den Clip drücken."""
import numpy as np, trimesh
from trimesh.creation import box, cylinder, extrude_polygon
from shapely.geometry import Polygon

# ---- Parameter (mm) ----
HOLE_SPACING = 58.0   # Dübelloch-Abstand (gemessen ca. 58, Langloch gleicht +-3 aus)
SLOT_TRAVEL  = 6.0
SCREW_D      = 4.5
HEAD_D       = 9.5
HOLE_Y       = 52.0   # Höhe der Dübellöcher über Unterkante (über dem Becher, frei zugänglich)
PLATE_W, PLATE_T = 80.0, 6.0
WALL         = 3.0
FOEHN_LEN    = 185.0

# Unterer Becher (Düse): geschlossen, Föhn wird von oben eingestellt
FLOOR_T      = 6.0
LOW_D        = 68.0   # Innen-Ø (Düse ca. 59-62)
LOW_H        = 30.0   # Becherhöhe über Boden (niedrig -> Föhn lässt sich schräg einführen)
FLOOR_HOLE_D = 40.0   # Luftloch, Düsenrand liegt auf dem Rand auf

# Oberer Clip (Heck): vorne offen, Föhn wird reingedrückt
UP_D         = 66.0   # Innen-Ø (Heck ca. 60-62)
UP_MOUTH     = 57.0   # Öffnung vorne, schmaler als Heck -> rastet ein
UP_Y0, UP_H  = 150.0, 32.0

TOTAL_H = UP_Y0 + UP_H
z0 = PLATE_T + max(LOW_D, UP_D)/2   # Föhnachse

def yrot(m):
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0])); return m
def cyl_y(r, y0, h, z=z0, sec=128):
    c = yrot(cylinder(radius=r, height=h, sections=sec)); c.apply_translation([0, y0+h/2, z]); return c
def cutter_y(poly_xz, y0, h):
    m = extrude_polygon(Polygon(poly_xz), h)
    m.apply_transform(np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0],[0,0,0,1]], float)); m.fix_normals()
    return m

plate = box([PLATE_W, TOTAL_H, PLATE_T]); plate.apply_translation([0, TOTAL_H/2, PLATE_T/2])
low_ro, up_ro = LOW_D/2+WALL, UP_D/2+WALL
body = trimesh.boolean.union([plate,
                              cyl_y(low_ro, 0, FLOOR_T+LOW_H),
                              cyl_y(up_ro, UP_Y0, UP_H)], engine='manifold')

cuts = [cyl_y(LOW_D/2, FLOOR_T, LOW_H+1),
        cyl_y(UP_D/2, UP_Y0-1, UP_H+2),
        cyl_y(FLOOR_HOLE_D/2, -1, FLOOR_T+2, sec=64)]
# Clip-Öffnung vorne mit Einlaufschräge
m2, ri = UP_MOUTH/2, UP_D/2
dz = np.sqrt(max(ri**2 - m2**2, 0))
cuts.append(cutter_y([(-m2, z0), (m2, z0), (m2, z0+dz), (m2+16, z0+50),
                      (-m2-16, z0+50), (-m2, z0+dz)], UP_Y0-1, UP_H+2))
# Langlöcher mit Senkung
for sx in (-1, 1):
    for dx in np.linspace(-SLOT_TRAVEL/2, SLOT_TRAVEL/2, 7):
        cx = sx*HOLE_SPACING/2 + dx
        s = cylinder(radius=SCREW_D/2, height=PLATE_T*3, sections=32); s.apply_translation([cx, HOLE_Y, PLATE_T/2])
        cs = trimesh.creation.cone(radius=HEAD_D/2, height=HEAD_D/2-SCREW_D/2+0.01, sections=32)
        cs.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        cs.apply_translation([cx, HOLE_Y, PLATE_T+0.01])
        hd = cylinder(radius=HEAD_D/2, height=1.0, sections=32); hd.apply_translation([cx, HOLE_Y, PLATE_T+0.4])
        cuts += [s, cs, hd]
body = trimesh.boolean.difference([body]+cuts, engine='manifold')
print('watertight', body.is_watertight, 'volume cm3', round(body.volume/1000, 1),
      'bounds', body.bounds.round(1).tolist())
print('Föhn-Oberkante über Halter-Unterkante:', FLOOR_T+FOEHN_LEN, 'mm; über Dübelloch:', FLOOR_T+FOEHN_LEN-HOLE_Y)
body.export('/home/user/Labuhn/foehnhalter/foehnhalter.stl')
