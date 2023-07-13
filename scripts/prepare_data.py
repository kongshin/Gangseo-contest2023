"""Turn the public source files into the English tables in data/.

The source files are not part of the repository because some of them list staff
names and phone numbers. data/README.md says where they come from and which file
names this script expects in data/raw/.
"""

import json

import geopandas as gpd
import pandas as pd

from _path import ROOT

RAW, OUT = ROOT / "data" / "raw", ROOT / "data"
KO = json.loads((ROOT / "scripts" / "raw_columns.json").read_text(encoding="utf-8"))
METRIC = 5179  # Korea 2000 / Unified CS, in metres


def read(name):
    for encoding in ("utf-8-sig", "cp949"):
        try:
            return pd.read_csv(RAW / name, encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Unknown encoding: {name}")


def coordinates(name, columns):
    table = read(name)
    return pd.DataFrame({"lon": table[columns["lon"]], "lat": table[columns["lat"]]})


def near_district(points, area):
    """Keep points inside the district or within 1 km of it."""
    geometry = gpd.GeoSeries(gpd.points_from_xy(points["lon"], points["lat"]), crs=4326)
    return points[geometry.to_crs(METRIC).within(area).to_numpy()].reset_index(drop=True)


def clean_stores():
    """Keep the five convenience store chains and repair names by hand."""
    c, fixes = KO["store"], KO["manual_fixes"]
    raw = read("stores.csv")
    raw = raw[raw[c["name"]].str.contains("|".join(KO["brands"]))].copy()
    raw["brand"] = raw[c["name"]].map(
        lambda name: next(brand for key, brand in KO["brands"].items() if key in name))
    raw = raw.drop(index=fixes["closed"])
    for row, branch in fixes["branch_names"].items():
        raw.loc[int(row), c["branch"]] = branch
    raw = raw.drop(index=fixes["duplicates"]).reset_index(drop=True)

    survey = read("entrance_survey.csv").drop_duplicates()
    survey["brand"] = survey[c["name"]].map(KO["brands"])
    survey = survey.set_index(["brand", c["branch"]])
    keys = pd.MultiIndex.from_frame(raw[["brand", c["branch"]]])
    matched = survey.reindex(keys)

    return pd.DataFrame({
        "store_id": range(1, len(raw) + 1),
        "brand": raw["brand"],
        "lon_source": raw[c["lon"]], "lat_source": raw[c["lat"]],
        "has_step": keys.isin(survey.index),
        "lon": matched[c["lon"]].to_numpy(), "lat": matched[c["lat"]].to_numpy(),
    })


def main():
    districts = gpd.read_file(RAW / "districts.shp")
    districts = gpd.GeoDataFrame({"district": districts["ADM_DR_NM"].map(KO["districts"])},
                                 geometry=districts.geometry, crs=districts.crs)
    districts.to_file(OUT / "districts.gpkg", driver="GPKG", layer="districts")
    area = districts.union_all().buffer(1000)

    for name, columns in [("bus_stops", KO["bus"]), ("stations", KO["station"]), ("chargers", KO["point"])]:
        near_district(coordinates(f"{name}.csv", columns), area).to_csv(OUT / f"{name}.csv", index=False)

    kinds = {"protection_zones": "Senior and disabled protection zone",
             "vocational": "Vocational rehabilitation facility",
             "community": "Community rehabilitation facility",
             "residential": "Residential facility"}
    facilities = [coordinates(f"facilities_{k}.csv", KO["point"]).assign(type=v) for k, v in kinds.items()]
    pd.concat(facilities)[["type", "lon", "lat"]].to_csv(OUT / "facilities.csv", index=False)

    population = read("population.csv")
    pd.DataFrame({"district": population["dong_3"].map(KO["districts"]),
                  "population": population["total"]}).to_csv(OUT / "population.csv", index=False)
    age = read("disability_by_age.csv")
    start = age["age_2"].str.extract(r"(\d+)")[0].astype(int)
    label = start.map(lambda a: "0-9" if a == 9 else ("80+" if a >= 80 else f"{a}-{a + 9}"))
    pd.DataFrame({"district": age["dong_3"].map(KO["districts"]), "age_group": label,
                  "people": age["num"]}).to_csv(OUT / "disability_by_age.csv", index=False)
    kind = read("disability_by_type.csv")
    pd.DataFrame({"district": kind["dong_3"].map(KO["districts"]), "sex": kind["sex"].map(KO["sex"]),
                  "type": kind["type_2"].map(KO["disability_type"]),
                  "people": kind["num"]}).to_csv(OUT / "disability_by_type.csv", index=False)

    stores = clean_stores()
    stores.to_csv(OUT / "stores.csv", index=False)
    print(f"{len(stores)} stores, {stores['has_step'].sum()} with a step at the entrance")


if __name__ == "__main__":
    main()
