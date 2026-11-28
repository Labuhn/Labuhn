"""Rendert Ansichten der Föhnhalter-Teile (Software-Renderer mit Painter-Algorithmus).
Eingabe: Montage-STLs in Koordinaten x quer, y aus der Wand, z oben."""
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

D = '/home/user/Labuhn/foehnhalter/'
def fine(m, e=2.5):
    v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=e)
    return trimesh.Trimesh(v, f)
halter = fine(trimesh.load(D + '_vorschau_halter.stl'))
wand = fine(trimesh.load(D + '_vorschau_wandteil.stl'))
SEAT = 2.4   # Halter sitzt ca. 2,4 mm tiefer als Nennlage (Keil)

def draw(ax, parts, az, el, title, lim):
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    R = Rx @ Rz
    L = np.array([-.45, -.75, .5]); L /= np.linalg.norm(L)
    polys, cols, depth = [], [], []
    for m, cmap in parts:
        V = m.vertices.copy(); V[:, 1] *= -1           # Betrachter vorne (y negativ = Richtung Kamera)
        N = m.face_normals.copy(); N[:, 1] *= -1
        P = V @ R.T; n = N @ R.T
        F = m.faces
        vis = n[:, 1] < 0.05
        idx = np.where(vis)[0]
        lit = np.clip(n[idx] @ L, 0, 1)
        polys.append(P[F[idx]][:, :, [0, 2]])
        cols.append(cmap(0.25 + 0.65*lit**0.8))
        depth.append(P[F[idx]][:, :, 1].mean(1))
    polys = np.concatenate(polys); cols = np.concatenate(cols); depth = np.concatenate(depth)
    o = np.argsort(-depth)
    ax.add_collection(PolyCollection(polys[o], facecolors=cols[o], edgecolors=cols[o], linewidths=0.25))
    c = polys.reshape(-1, 2).mean(0)
    ax.set_xlim(c[0]-lim, c[0]+lim); ax.set_ylim(c[1]-lim, c[1]+lim)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=12)

def moved(m, dz=0.0, dy=0.0):
    t = m.copy(); t.apply_translation([0, dy, dz]); return t

grey, blue = plt.cm.bone, plt.cm.Blues
H = moved(halter, -SEAT)
fig, axs = plt.subplots(2, 3, figsize=(18, 12))
draw(axs[0, 0], [(H, grey)], -35, 25, 'Montiert – schräg von vorne', 70)
draw(axs[0, 1], [(H, grey)], 0, 0, 'Montiert – von vorne (Wandteil unsichtbar)', 70)
draw(axs[0, 2], [(H, grey)], 0, 89, 'Montiert – von oben (Wand oben)', 70)
draw(axs[1, 0], [(wand, blue), (moved(halter, 80, 0), grey)], -40, 18, 'Aufschieben: Halter von oben auf das Wandteil', 95)
draw(axs[1, 1], [(wand, blue)], -25, 15, 'Wandteil (wird angeschraubt)', 55)
draw(axs[1, 2], [(halter, grey)], 150, 15, 'Halter von hinten: Schwalbenschwanz-Tasche', 70)
plt.tight_layout(); plt.savefig(D + 'fotos.png', dpi=80)
