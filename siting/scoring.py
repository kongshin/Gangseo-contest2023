"""Score every 300 m cell of the district on five criteria.

    score = bus stops + wheelchair chargers + welfare facilities   (count / max count)
          + share of disabled residents                            (ratio / max ratio)
          + subway access                                          (1, 0.5 or 0)
"""

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

from . import database

METRIC = 5179  # Korea 2000 / Unified CS, in metres
CELL = 300
CRITERIA = ["bus_score", "charger_score", "facility_score", "resident_score", "subway_score"]


def load_points(path, lon="lon", lat="lat"):
    table = pd.read_csv(path)
    points = gpd.GeoDataFrame(table, geometry=gpd.points_from_xy(table[lon], table[lat]), crs=4326)
    return points.to_crs(METRIC)


def make_grid(districts, size=CELL):
    """Square cells that start at the upper left corner and touch the study area."""
    left, bottom, right, top = districts.total_bounds
    columns = np.arange(left, right, size)
    rows = np.arange(top, bottom, -size)
    cells = [box(x, y - size, x + size, y) for x in columns for y in rows]
    grid = gpd.GeoDataFrame(geometry=cells, crs=districts.crs)
    grid = grid[grid.intersects(districts.union_all())].reset_index(drop=True)
    grid.insert(0, "cell_id", range(1, len(grid) + 1))
    return grid


def count_in_cells(grid, points):
    joined = gpd.sjoin(points[["geometry"]], grid[["geometry"]], predicate="within")
    return joined.groupby("index_right").size().reindex(grid.index, fill_value=0)


def subway_score(grid, stations, near=300, far=500):
    """1 point if the cell reaches within 300 m of a station, 0.5 within 500 m."""
    everywhere = stations.union_all()
    return np.where(grid.intersects(everywhere.buffer(near)), 1.0,
                    np.where(grid.intersects(everywhere.buffer(far)), 0.5, 0.0))


def resident_score(grid, districts):
    """Share of disabled residents. A cell on a border takes the higher district."""
    ratio = database.run("ratio_by_district").set_index("district")["ratio"]
    scored = districts.assign(value=districts["district"].map(ratio / ratio.max()))
    joined = gpd.sjoin(grid[["geometry"]], scored[["value", "geometry"]], predicate="intersects")
    return joined.groupby(level=0)["value"].max()


def score_grid(data):
    """Return the grid with counts, the five scores and their sum."""
    districts = gpd.read_file(data / "districts.gpkg")
    grid = make_grid(districts)
    for name, filename in [("bus", "bus_stops"), ("charger", "chargers"), ("facility", "facilities")]:
        counts = count_in_cells(grid, load_points(data / f"{filename}.csv"))
        grid[f"{name}_count"] = counts
        grid[f"{name}_score"] = counts / counts.max()
    grid["resident_score"] = resident_score(grid, districts)
    grid["subway_score"] = subway_score(grid, load_points(data / "stations.csv"))
    grid["score"] = grid[CRITERIA].sum(axis=1)
    return grid, districts
