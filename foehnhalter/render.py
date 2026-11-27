import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
m = trimesh.load(sys.argv[1] if len(sys.argv)>1 else 'foehnhalter_modell.stl')
V = m.vertices[:, [0,2,1]].copy(); V[:,1] *= -1   # x rechts, z (aus Wand) -> Tiefe, y oben
V = V - V.mean(0)
N = m.face_normals[:, [0,2,1]].copy(); N[:,1] *= -1
def view(az, el):
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    Rx = np.array([[1,0,0],[0,np.cos(e),-np.sin(e)],[0,np.sin(e),np.cos(e)]])
    R = Rx @ Rz
    P = V @ R.T; n = N @ R.T
    F = m.faces
    depth = P[F][:,:,1].mean(1)                      # y = Tiefe (groesser = weiter weg)
    vis = n[:,1] < 0.05                              # dem Betrachter zugewandt
    idx = np.where(vis)[0]; idx = idx[np.argsort(-depth[idx])]
    L = np.array([-.45,-.7,.55]); L/=np.linalg.norm(L)
    lit = np.clip(n[idx]@L,0,1)
    cols = plt.cm.bone(0.18+0.72*lit**0.8)
    polys = P[F[idx]][:,:,[0,2]]
    return polys, cols
fig, axs = plt.subplots(1,3, figsize=(18,9))
for ax,(az,el,t) in zip(axs,[(-35,28,'Schräg von vorne'),(0,0,'Von vorne (Wand dahinter)'),(90,5,'Von der Seite (Wand links)')]):
    p,c = view(az,el)
    ax.add_collection(PolyCollection(p, facecolors=c, edgecolors=c, linewidths=0.3))
    ax.set_xlim(-75,75); ax.set_ylim(-60,60); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(t)
plt.tight_layout(); plt.savefig('fotos.png', dpi=80)
