# Data

All tables come from Korean public data portals and were translated into English. Files that list staff names or phone numbers were reduced to type and coordinates.

| File | Content | Source |
|---|---|---|
| `stores.csv` | 333 convenience stores of five chains, with a flag for a step at the entrance (see below) | [Public Data Portal](https://www.data.go.kr), store information of the Small Enterprise and Market Service, plus a street-view check of the entrances |
| `districts.gpkg` | Boundaries of the 20 administrative districts (June 2021) | National Spatial Data Infrastructure Portal |
| `bus_stops.csv`, `stations.csv` | Bus stops and subway stations in or within 1 km of Gangseo-gu | [Seoul Open Data Plaza](https://data.seoul.go.kr) |
| `population.csv`, `disability_by_age.csv`, `disability_by_type.csv` | Residents and registered disabled residents by district | Seoul Open Data Plaza |
| `facilities.csv` | 71 welfare facilities and protection zones | Seoul Open Data Plaza, Gangseo-gu Open Data |
| `chargers.csv` | Fast chargers for electric wheelchairs | Gangseo-gu Open Data |
| `store_names.csv` | Romanised names of the 24 candidate stores | |
| `site_review.csv` | What can be installed at the five recommended stores | Street-view check |

In `stores.csv`, `has_step` is true for the 132 stores where street view showed a step or stairs. The other 201 are 106 stores without a step and 95 whose entrance could not be checked.

The file also holds two positions per store. `lon_source` and `lat_source` are the published ones. `lon` and `lat` were geocoded from the street address and are the ones used in the analysis. They exist only for stores with a step.

`scripts/prepare_data.py` creates these tables from the original downloads in `data/raw/`, which is not part of the repository.
