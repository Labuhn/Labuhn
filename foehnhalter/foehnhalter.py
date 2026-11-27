"""Föhnhalter, parametrisch. Achsen: x = quer, y = nach oben, z = von der Wand weg.
Druckausrichtung: Rückseite (z=0) auf das Druckbett -> keine Stützen nötig."""
import numpy as np, trimesh
from trimesh.creation import box, cylinder, extrude_polygon
from shapely.geometry import Polygon

# ---- Parameter (mm) ----
HOLE_SPACING = 58.0   # Dübelloch-Abstand (gemessen ca. 58, Langloch gleicht +-3 aus)
SLOT_TRAVEL  = 6.0    # Langloch-Länge zusätzlich zum Schraubendurchmesser
SCREW_D      = 4.5
HEAD_D       = 9.5
HOLE_Y       = 35.0   # Höhe der Dübellöcher über Unterkante der Halterung
PLATE_W, PLATE_T = 76.0, 6.0
FLOOR_T      = 6.0    # Boden unter dem Föhn-Heck
BARREL_D     = 64.0   # Innendurchmesser der Halter (Föhn ca. 58-65 mm)
WALL         = 3.0
MOUTH        = 60.0   # Öffnung vorne (etwas schmaler als Föhn -> Klemmsitz)
LOW_H        = 50.0   # unterer Ring: Höhe
UP_Y0, UP_H  = 130.0, 45.0  # oberer Ring: Start (über Unterkante) und Höhe
TOTAL_H      = UP_Y0 + UP_H

Ri = BARREL_D/2; Ro = Ri+WALL
z0 = PLATE_T + Ri           # Föhnachse

def ring(y0,h):
    c = cylinder(radius=Ro, height=h, sections=96)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))  # Achse -> y
    c.apply_translation([0,y0+h/2,z0])
    return c
def cutter_y(poly_xz, y0, h):
    # Polygon in (x,z) entlang y extrudieren: (px,py,pz) -> (x=px, y=pz, z=py)
    m = extrude_polygon(Polygon(poly_xz), h)
    T = np.array([[1,0,0,0],[0,0,1,y0],[0,1,0,0],[0,0,0,1]],float)
    m.apply_transform(T); m.fix_normals()
    return m
def inner(y0,h):
    c = cylinder(radius=Ri, height=h+2, sections=96)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    c.apply_translation([0,y0+h/2,z0]); return c

# Grundplatte
plate = box([PLATE_W, TOTAL_H, PLATE_T]); plate.apply_translation([0,TOTAL_H/2,PLATE_T/2])
parts=[plate]
# Boden (Scheibe), Unterkante y=0
floor = cylinder(radius=Ro, height=FLOOR_T, sections=96)
floor.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
floor.apply_translation([0,FLOOR_T/2,z0]); parts.append(floor)
parts += [ring(0,LOW_H), ring(UP_Y0,UP_H)]
body = trimesh.boolean.union(parts, engine='manifold')

# Innenraum ausschneiden (Boden bleibt stehen: ab y=FLOOR_T)
cuts=[inner(FLOOR_T, LOW_H-FLOOR_T), inner(UP_Y0, UP_H)]
# Frontöffnung mit Einlaufschräge
mouth=[(-MOUTH/2,z0),(MOUTH/2,z0),(MOUTH/2,z0+11),(MOUTH/2+14,z0+45),(-MOUTH/2-14,z0+45),(-MOUTH/2,z0+11)]
cuts += [cutter_y(mouth,FLOOR_T,LOW_H-FLOOR_T+0.01), cutter_y(mouth,UP_Y0,UP_H)]
# Luftloch im Boden (Heck-Gitter bleibt frei, Wasser läuft ab)
hole = cylinder(radius=14, height=FLOOR_T*3, sections=48)
hole.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
hole.apply_translation([0,FLOOR_T/2,z0+2]); cuts.append(hole)
# Langlöcher mit Senkung (von vorn, z=PLATE_T)
for sx in (-1,1):
    cx = sx*HOLE_SPACING/2
    for dx in np.linspace(-SLOT_TRAVEL/2, SLOT_TRAVEL/2, 7):
        s = cylinder(radius=SCREW_D/2, height=PLATE_T*3, sections=32)
        s.apply_translation([cx+dx,HOLE_Y,PLATE_T/2])
        cuts.append(s)
        cs = trimesh.creation.cone(radius=HEAD_D/2, height=HEAD_D/2-SCREW_D/2+0.01, sections=32)  # Spitze +z
        cs.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))      # Spitze -z
        cs.apply_translation([cx+dx,HOLE_Y,PLATE_T+0.01]) ; cuts.append(cs)
        hd = cylinder(radius=HEAD_D/2, height=1.0, sections=32); hd.apply_translation([cx+dx,HOLE_Y,PLATE_T+0.4]); cuts.append(hd)
body = trimesh.boolean.difference([body]+cuts, engine='manifold')
print('watertight',body.is_watertight,'volume cm3',round(body.volume/1000,1),'bounds',body.bounds.round(1).tolist())
body.export('/home/user/Labuhn/foehnhalter/foehnhalter.stl')
