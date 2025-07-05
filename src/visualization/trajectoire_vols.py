import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from io import BytesIO


def geo_to_cartesian(lat: float, lon: float, radius: float = 1) -> np.ndarray:
    '''
    Convertit latitude/longitude en coordonnées cartésiennes sur une sphère
    --------------
    lat : float
        Latitude en degrés
    lon : float
        Longitude en degrés
    radius : float
        Rayon de la sphère (par défaut 1)
    '''
    # Conversion des coordonnées géographiques en coordonnées cartésiennes
    lat_rad = np.radians(lat)
    lon_rad = np.radians(lon)
    # Formule de conversion
    x = radius * np.cos(lat_rad) * np.cos(lon_rad)
    y = radius * np.cos(lat_rad) * np.sin(lon_rad)
    z = radius * np.sin(lat_rad)
    # Retourne les coordonnées cartésiennes
    return np.array([x, y, z])


def slerp(p0: np.ndarray, p1: np.ndarray, t_array: np.ndarray) -> np.ndarray:
    '''
    Interpolation sphérique (grand cercle) entre deux vecteurs unitaires
    --------------
    p0 : array_like
        Premier vecteur unitaire
    p1 : array_like
        Deuxième vecteur unitaire
    t_array : array_like
        Valeurs de paramètre pour l'interpolation
    '''
    omega = np.arccos(np.clip(np.dot(p0, p1), -1.0, 1.0))
    so = np.sin(omega)
    return [(np.sin((1 - t) * omega) / so) * p0 + (np.sin(t * omega) / so) * p1 for t in t_array]


def plot_air_route(loc_depart, loc_arrivee, nb_points=100, dpi=300, size=(8, 6)):
    """Génère une trajectoire géodésique 3D et retourne une image PIL"""
    p0 = geo_to_cartesian(*loc_depart)
    p1 = geo_to_cartesian(*loc_arrivee)
    p0 /= np.linalg.norm(p0)
    p1 /= np.linalg.norm(p1)

    t_vals = np.linspace(0, 1, nb_points)
    arc = np.array(slerp(p0, p1, t_vals))

    alt = 0.05 * np.sin(np.pi * t_vals)
    norms = np.linalg.norm(arc, axis=1)
    elevated = arc + (arc.T / norms * alt).T
    x, y, z = elevated.T

    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, projection='3d')

    # Wireframe de la Terre
    u, v = np.mgrid[0:2 * np.pi:60j, 0:np.pi:30j]
    ax.plot_wireframe(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v), color='lightgray', alpha=0.4)

    ax.plot(x, y, z, color='crimson', linewidth=2)
    ax.scatter(*p0, color='navy', s=50)
    ax.scatter(*p1, color='darkgreen', s=50)

    ax.set_box_aspect([1, 1, 1])
    ax.axis('off')
    plt.tight_layout()

    # Sauvegarde dans un buffer mémoire
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight', transparent=True)
    plt.close(fig)
    buf.seek(0)

    return Image.open(buf)
