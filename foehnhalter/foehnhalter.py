"""Föhnhalter, zweiteilig.

1) Wandteil: flache Platte, mit 2x Würth ASSY 4x35 Senkkopf an die alten Dübel
   geschraubt. Die Seitenkanten sind als Schwalbenschwanz hinterschnitten, und
   die Platte wird nach oben 2 mm schmaler (Keil).
2) Halter: wird von vorne angesetzt und von oben auf das Wandteil geschoben.
   Der Keil zieht die Verbindung spielfrei fest; das Gewicht des Föhns drückt
   sie nur noch fester. Das Wandteil und die Schrauben sind danach unsichtbar.
   Der Föhn wird mit der Düse nach unten von rechts in den Ring geschoben, der
   Griff zeigt nach links und liegt auf dem Ring auf.

Koordinaten: x quer (von vorne gesehen rechts = +), y von der Wand weg, z nach oben.
Halter wird so gedruckt wie modelliert (Ring unten auf dem Bett, keine Stützen).
Wandteil wird mit der Rückseite auf dem Bett gedruckt (Export ist schon gedreht)."""
import math, numpy as np, trimesh
from manifold3d import Manifold, CrossSection

OUT = '/home/user/Labuhn/foehnhalter/'

# ---------------- Wandteil ----------------
HOLE_SPACING = 58.0    # Dübelloch-Abstand
SLOT_TRAVEL  = 5.0     # Langloch +-2,5 mm
SCREW_D      = 4.5     # Durchgang 4-mm-Schraube
HEAD_D, HEAD_K = 8.0, 2.5   # Würth ASSY 4 CS 4x35 (Art. 019004035): dh 8, k 2,5
HEAD_CLEAR, SINK_EXTRA = 0.4, 0.2
P_T      = 7.0         # Plattendicke
P_WB     = 82.0        # Breite unten (vorne gemessen)
P_WT     = 76.0        # Breite oben  -> Keil (3 mm je Seite auf 64 mm)
P_H      = 64.0        # Höhe bis Dachkante (vorne)
P_ROOF   = P_T         # 45°-Dach, hinten um P_T höher
UNDERCUT = 3.0         # Hinterschnitt je Seite
FLAT     = 2.0         # gerader Anteil an der Wand, bevor die Schräge beginnt
P_CORNER = 5.0         # Eckradius (Ansicht von vorne)
HOLE_Z   = 56.0        # Höhe der Schrauben über Unterkante

# ---------------- Halter ----------------
CLR_X, CLR_Y, CLR_TOP = 0.1, 0.3, 3.5    # Spiel; Keil sitzt ca. 2 mm vor dem Dachanschlag fest
B_W, B_H, B_D = 94.0, 86.0, 17.0         # Rückenteil: Breite, Höhe, Tiefe
B_CORNER = 18.0                          # Eckradius von vorne gesehen
B_EDGE   = 6.0                           # Kantenrundung vorne
RING_D, RING_WALL, RING_H = 70.0, 5.0, 22.0
OPEN_W, OPEN_SIDE = 62.0, 1              # Öffnung 62 mm, rechts
BLEND    = 10.0
RES      = 0.7

# =============== Hilfen ===============
def smin(a, b, k):
    h = max(k-abs(a-b), 0.0)/k; return min(a, b) - h*h*k*0.25
def smax(a, b, k): return -smin(-a, -b, k)
def seg2(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay; t = max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-ax-t*dx, py-ay-t*dy)
def to_trimesh(m):
    mm = m.to_mesh(); t = trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts); t.merge_vertices(); return t

def half_w(z, extra=0.0):
    """halbe Plattenbreite vorne in Höhe z (Keil: oben schmaler)"""
    return P_WB/2 - (P_WB-P_WT)/2*z/P_H + extra

def dovetail(cx=0.0, cy=0.0, ctop=0.0, y_back=0.0, z_bot=0.0):
    """Schwalbenschwanz-Körper (Wandteil bzw. Tasche mit Spiel).
    Profil: gerader Steg an der Wand (y_back..FLAT), darüber nach vorne breiter
    werdende Schräge (Hinterschnitt). Nach oben keilförmig schmaler, oben 45°-Dach.
    Da das Profil nicht konvex ist, wird es aus zwei konvexen Hüllen zusammengesetzt."""
    k = math.hypot(UNDERCUT, P_T-FLAT)/(P_T-FLAT)     # Spiel senkrecht zur Schräge
    yf = P_T + cy                                     # Vorderseite
    top = P_H + ctop
    def hb(z): return half_w(z) - UNDERCUT + cx*k
    def hw(z): return hb(z) + UNDERCUT*(yf-FLAT)/(P_T-FLAT)
    def roof(y): return top + (yf - y)                # 45°-Dach
    def poly_at(pts, z): return Manifold.extrude(CrossSection([pts]), 0.01).translate((0, 0, z))
    def line(x, y, z): return Manifold.cube((2*x, 0.01, 0.01)).translate((-x, y, z))
    # Steg an der Wand
    yo = FLAT + 0.3                                   # Steg greift etwas in die Schräge (saubere Vereinigung)
    def rect(z): return [(-hb(z), y_back), (hb(z), y_back), (hb(z), yo), (-hb(z), yo)]
    z_f = roof(yo)
    web = Manifold.batch_hull([poly_at(rect(z_bot), z_bot), poly_at(rect(z_f), z_f),
                               line(hb(roof(y_back)), y_back, roof(y_back))])
    # Schräger Teil
    e = 0.2; se = UNDERCUT*e/(P_T-FLAT)               # Schräge leicht nach unten verlängert (in den Steg hinein)
    def trap(z): return [(-(hb(z)-se), FLAT-e), (hb(z)-se, FLAT-e), (hw(z), yf), (-hw(z), yf)]
    wing = Manifold.batch_hull([poly_at(trap(z_bot), z_bot), poly_at(trap(top), top),
                                line(hb(roof(FLAT-e))-se, FLAT-e, roof(FLAT-e))])
    return web + wing

# =============== Wandteil ===============
plate = dovetail()
# Ecken von vorne gesehen abrunden
rr = CrossSection.square((P_WB - 2*P_CORNER, P_H + P_ROOF - 2*P_CORNER)).translate((-(P_WB/2-P_CORNER), P_CORNER))
rr = rr.offset(P_CORNER, circular_segments=48)
rr_prism = Manifold.extrude(rr, P_T + 2).rotate((90, 0, 0)).translate((0, P_T + 1, 0))
plate = plate ^ rr_prism
# Langlöcher mit Senkung nach Würth-Kopfmaßen
D_TOP, SINK_H = HEAD_D + HEAD_CLEAR, HEAD_K + SINK_EXTRA
cuts = []
for sx in (-1, 1):
    ends = []
    for dx in (-SLOT_TRAVEL/2, SLOT_TRAVEL/2):
        shaft = Manifold.cylinder(P_T+2, SCREW_D/2, SCREW_D/2, 48).translate((0, 0, -1))
        cone = Manifold.cylinder(SINK_H, SCREW_D/2, D_TOP/2, 64).translate((0, 0, P_T-SINK_H))
        above = Manifold.cylinder(8.0, D_TOP/2, D_TOP/2, 64).translate((0, 0, P_T))
        ends.append([m.rotate((-90, 0, 0)).translate((sx*HOLE_SPACING/2+dx, 0, HOLE_Z)) for m in (shaft, cone, above)])
    cuts += [Manifold.batch_hull([ends[0][k], ends[1][k]]) for k in range(3)]
plate = plate - Manifold.batch_boolean(cuts, 0)

# =============== Halter (SDF, aus einem Guss) ===============
ri = RING_D/2; rc = ri + RING_WALL/2
y0 = B_D + ri + RING_WALL + 1.0          # Ring 1 mm vor dem Rücken, Verschmelzung füllt den Spalt
def sdf(x, y, z):
    # Rückenteil: von vorne gesehen abgerundetes Rechteck, vorne weich gerundete Kanten, hinten plan
    qx = abs(x) - (B_W/2 - B_CORNER); qz = abs(z - B_H/2) - (B_H/2 - B_CORNER)
    d2 = min(max(qx, qz), 0.0) + math.hypot(max(qx, 0.0), max(qz, 0.0)) - B_CORNER
    ext = 6.0
    wx = d2 + B_EDGE; wy = abs(y - (B_D-ext)/2) - (B_D+ext)/2 + B_EDGE
    body = min(max(wx, wy), 0.0) + math.hypot(max(wx, 0.0), max(wy, 0.0)) - B_EDGE
    # Ring mit rundem Querschnitt
    rho = math.hypot(x, y-y0)
    ring = seg2(rho, z, rc, RING_WALL/2, rc, RING_H-RING_WALL/2) - RING_WALL/2
    d = smin(body, ring, BLEND)
    d = smax(d, ri - rho, 2.5)                         # Bohrung
    xs = x*OPEN_SIDE                                   # seitliche Öffnung mit Trichter
    hw = OPEN_W/2 + 0.7*max(0.0, xs - 22.0)
    d = smax(d, -max(10.0 - xs, abs(y-y0) - hw), 6.0)   # weich verrundete Enden
    d = max(d, -y)                                     # Rücken plan an der Wand
    return -d
holder = Manifold.level_set(sdf, [-52, -1, -1, 52, y0+ri+RING_WALL+2, B_H+1], RES)
pocket = dovetail(cx=CLR_X, cy=CLR_Y, ctop=CLR_TOP, y_back=-1.0, z_bot=-1.0)
holder = holder - pocket
holder = holder.trim_by_plane((0, 0, 1), 0.3).translate((0, 0, -0.3))   # plane Druckauflage

# =============== Export ===============
H = to_trimesh(holder); P = to_trimesh(plate)
for n, m in (('Halter', H), ('Wandteil', P)):
    print(n, 'watertight', m.is_watertight, 'Volumen cm3', round(m.volume/1000, 1), 'Maße', (m.extents).round(1).tolist())
H.export(OUT + 'foehnhalter_halter.stl')
Pd = P.copy(); Pd.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0]))
Pd.apply_translation(-Pd.bounds[0]); Pd.export(OUT + 'foehnhalter_wandteil.stl')
# Montagezustand für die Vorschau
P.export(OUT + '_vorschau_wandteil.stl'); H.export(OUT + '_vorschau_halter.stl')
print('Ring-Oberkante unter Schrauben:', round(HOLE_Z - RING_H, 1), 'mm')
