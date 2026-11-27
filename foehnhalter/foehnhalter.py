"""Föhnhalter: einfacher Ring. Föhn wird mit der Düse nach unten von oben
durchgesteckt und hängt mit dem Griffansatz auf dem Ring.
Achsen im Modell: x = quer, y = nach oben, z = von der Wand weg.
STL wird so exportiert, dass "oben" = Z im Slicer ist: Ring flach aufs Bett,
Platte steht senkrecht -> keine Stützen nötig."""
import numpy as np, trimesh
from trimesh.creation import box, cylinder

# ---- Parameter (mm) ----
HOLE_SPACING = 58.0   # Dübelloch-Abstand (gemessen ca. 58, Langloch gleicht +-3 aus)
SLOT_TRAVEL  = 6.0
SCREW_D      = 4.5
HEAD_D       = 9.5
PLATE_W, PLATE_T = 80.0, 6.0
RING_D       = 70.0   # Innen-Ø (Föhn ca. 58-65 mm, Griffansatz passt nicht durch)
RING_WALL    = 4.0
RING_H       = 25.0
HOLE_Y       = RING_H + 22.0   # Dübellöcher über dem Ring, frei zugänglich
PLATE_H      = HOLE_Y + 22.0

z0 = PLATE_T + RING_D/2
def cyl_y(r, y0, h, z=z0, sec=128):
    c = cylinder(radius=r, height=h, sections=sec)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))
    c.apply_translation([0, y0+h/2, z]); return c

plate = box([PLATE_W, PLATE_H, PLATE_T]); plate.apply_translation([0, PLATE_H/2, PLATE_T/2])
body = trimesh.boolean.union([plate, cyl_y(RING_D/2+RING_WALL, 0, RING_H)], engine='manifold')
cuts = [cyl_y(RING_D/2, -1, RING_H+2)]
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
body.export('/home/user/Labuhn/foehnhalter/foehnhalter_modell.stl')   # y = oben (für render.py)
druck = body.copy()
druck.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))  # y -> z
druck.apply_translation(-druck.bounds[0])
druck.export('/home/user/Labuhn/foehnhalter/foehnhalter.stl')
