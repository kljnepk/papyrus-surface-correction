"""Reconstruct the starting strip from a CT crop and the known fibre prefix."""
import hashlib
import numpy as np
from fibre_score import sample_stations


def seed_from_prefix(ct, prefix):
    """Use the last prefix point, the 8-voxel chord and the local CT normal."""
    if ct.shape != (128, 128, 128) or ct.dtype != np.uint8:
        raise ValueError("Expected a normalized 128³ uint8 crop")
    prefix = np.asarray(prefix, dtype=np.float64)
    if prefix.shape != (9, 3) or not np.isfinite(prefix).all():
        raise ValueError("Expected nine finite sampled positions")
    anchor = prefix[-1]
    center = np.rint(anchor).astype(int)
    if np.any((center < 8) | (center > 119)):
        raise ValueError("Anchor outside the CT support")
    patch = ct[tuple(slice(c - 8, c + 9) for c in center)].astype(float)
    for axis in range(3):
        pad = [(0, 0)] * 3
        pad[axis] = (1, 1)
        p = np.moveaxis(np.pad(patch, pad, mode="edge"), axis, 0)
        patch = np.moveaxis((p[:-2] + 2 * p[1:-1] + p[2:]) / 4, 0, axis)
    grad = np.stack(np.gradient(patch), axis=-1)[2:-2, 2:-2, 2:-2].reshape(-1, 3)
    weights = np.exp(-np.sum((np.indices((13, 13, 13)) - 6)**2, axis=0).ravel() / 18.)
    eig, axes = np.linalg.eigh(grad.T @ (grad * weights[:, None]))
    if eig[-1] - eig[-2] <= 1e-10 * max(1., eig[-1]):
        raise ValueError("No stable CT normal")
    normal = axes[:, -1]
    if normal[np.argmax(np.abs(normal))] < 0:
        normal = -normal
    along = prefix[-1] - prefix[0]
    if np.linalg.norm(along) < 1e-7:
        raise ValueError("Zero prefix chord")
    along /= np.linalg.norm(along)
    along -= normal * np.dot(normal, along)
    if np.linalg.norm(along) < .35:
        raise ValueError("Prefix too close to the CT normal")
    along /= np.linalg.norm(along)
    across = np.cross(normal, along)
    return (anchor + 2 * np.arange(-2, 1)[:, None, None] * along
            + 1.5 * np.arange(-4, 5)[None, :, None] * across).astype("<f4")


def registered_seed(ct, nml, block, start):
    prefix = sample_stations(nml, block, start, np.arange(-8, 1))
    grid = seed_from_prefix(ct, prefix)
    if hashlib.sha256(grid.tobytes()).hexdigest() != start["seed_sha256"]:
        raise ValueError(f"{start['id']} reconstructed seed differs from the original")
    return grid
