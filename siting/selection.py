"""Pick candidate stores inside the best cells and group them by location."""

import geopandas as gpd
import numpy as np
from sklearn.cluster import KMeans

from .scoring import load_points

TOP_CELLS = 40
CLUSTERS = 5


def candidate_stores(grid, stores_csv, top=TOP_CELLS):
    """Stores with a step at the entrance that lie in one of the top cells.

    Stores that share one position are counted once.
    """
    stores = load_points(stores_csv, "lon", "lat")
    stores = stores[stores["has_step"]]
    best = grid.nlargest(top, "score")
    joined = gpd.sjoin(stores, best[["cell_id", "score", "geometry"]], predicate="within")
    joined = joined.sort_values("store_id").drop_duplicates("geometry")
    return joined.drop(columns="index_right").reset_index(drop=True)


def farthest_first(xy, k):
    """Starting centres: the two most distant points, then always the farthest one.

    QGIS starts its K-means tool this way, so the result needs no random seed.
    """
    distance = np.linalg.norm(xy[:, None] - xy[None], axis=2)
    chosen = list(np.unravel_index(distance.argmax(), distance.shape))
    while len(chosen) < k:
        chosen.append(int(distance[:, chosen].min(axis=1).argmax()))
    return xy[chosen]


def cluster(stores, k=CLUSTERS):
    """K-means on projected coordinates. Clusters are numbered from north to south."""
    xy = np.column_stack([stores.geometry.x, stores.geometry.y])
    model = KMeans(k, init=farthest_first(xy, k), n_init=1).fit(xy)
    order = np.argsort(-model.cluster_centers_[:, 1])
    rank = np.empty(k, dtype=int)
    rank[order] = np.arange(1, k + 1)
    return rank[model.labels_]
