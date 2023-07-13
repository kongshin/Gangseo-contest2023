"""Score the grid, select candidate stores, cluster them and write results/."""

import pandas as pd

from _path import ROOT
from siting import database
from siting.scoring import CRITERIA, score_grid
from siting.selection import TOP_CELLS, candidate_stores, cluster

DATA, OUT = ROOT / "data", ROOT / "results"


def analyse():
    grid, districts = score_grid(DATA)
    stores = candidate_stores(grid, DATA / "stores.csv")
    stores["cluster"] = cluster(stores)
    names = pd.read_csv(DATA / "store_names.csv").set_index("store_id")["name"]
    stores["name"] = stores["store_id"].map(names)
    return grid, districts, stores


def main():
    grid, _, stores = analyse()
    review = pd.read_csv(DATA / "site_review.csv")
    print(f"{len(grid)} cells, score {grid['score'].min():.3f} to {grid['score'].max():.3f}")
    print(f"{len(stores)} candidate stores in {stores['cell_id'].nunique()} of the top {TOP_CELLS} cells")

    counts = ["bus_count", "charger_count", "facility_count"]
    table = grid[["cell_id", *counts, *CRITERIA, "score"]].copy()
    table["top40"] = table["score"].rank(ascending=False, method="first") <= TOP_CELLS
    table.round(4).to_csv(OUT / "grid_scores.csv", index=False)

    columns = ["cluster", "store_id", "brand", "name", "cell_id", "score", "lon", "lat"]
    ranked = stores[columns].sort_values(["cluster", "score"], ascending=[True, False]).round(4)
    ranked.to_csv(OUT / "candidates.csv", index=False)
    final = ranked.merge(review, on="store_id")
    final.to_csv(OUT / "final_sites.csv", index=False)
    print(final.drop(columns=["lon", "lat"]).to_string(index=False))

    for query in ("by_age", "by_type", "ratio_by_district"):
        database.run(query).to_csv(OUT / f"{query}.csv", index=False)


if __name__ == "__main__":
    main()
