# Site Selection for Accessible Convenience Stores

[![Report](https://img.shields.io/badge/Report-PDF-B31B1B)](report/report.pdf)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](requirements.txt)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-spatial%20analysis-139C5A)](https://geopandas.org)
[![License](https://img.shields.io/badge/License-MIT-2E7D32)](LICENSE)

**2023 Gangseo-gu Big Data Contest** (Seoul, Korea)

Which convenience stores in Gangseo-gu should get a ramp first? Of the 238 store entrances that could be checked on street view, 132 (55%) have a step. This project scores the whole district on a 300 m grid, finds the stores where a ramp would reach the most people with limited mobility, and recommends five of them.

![Map of Gangseo-gu with the score of each grid cell, the 24 candidate stores in five areas and the five recommended stores](assets/result_map.png)

## How it works

![Four small maps: 333 stores, scores of 536 grid cells, 24 shortlisted stores, and one chosen store in each of five areas](assets/steps.png)

1. **Map.** 333 stores of five chains, with a street-view check of the entrance.
2. **Score.** Each of the 536 cells gets five scores between 0 and 1, added with equal weight.
3. **Shortlist.** The 40 best cells contain 24 stores with a step, spread over 16 cells.
4. **Choose.** K-means groups the shortlist into five areas so that the support is spread out. One store per area is chosen by looking at its entrance.

| Criterion | Score of a cell |
|---|---|
| Bus stops, wheelchair chargers, welfare facilities | Count in the cell ÷ highest count |
| Disabled residents | Share of the district's population ÷ highest share |
| Subway access | 1 within 300 m of a station, 0.5 within 500 m, otherwise 0 |

![Five small maps with the score of each criterion](assets/criteria.png)

## Recommended stores

![Surroundings of the five recommended stores with bus stops, subway stations, welfare facilities and wheelchair chargers](assets/sites.png)

| Area | Store | Cell score | Entrance today | Ramp | Call bell | Kiosk |
|---|---|---|---|---|---|---|
| 1 | GS25 Banghwa Haengbok | 1.99 | Movable metal steps | ✓ | ✓ | |
| 2 | GS25 Gangseo Hanbit | 1.86 | Wooden step | ✓ | ✓ | |
| 3 | CU Deungchon 5-danji | 2.13 | Movable metal steps | ✓ | ✓ | ✓ |
| 4 | CU Hwagok Ildeung | 1.85 | Movable metal steps | ✓ | ✓ | ✓ |
| 5 | CU Hwagok Samsung | 1.89 | Movable metal steps | ✓ | ✓ | |

A kiosk needs a wide entrance, which only two of the five have. All items together cost about 41.5 million KRW, 40 million of it for the two barrier-free kiosks.

## Who lives here

![Registered disabled residents by age, and their share of the population in each of the 20 districts](assets/demographics.png)

64% of the registered disabled residents are 60 or older. Their share of the population differs a lot between neighbourhoods, from 1.5% in Yeomchang-dong to 9.7% in Gayang 2-dong. The numbers come from the SQL queries in [`sql/queries.sql`](sql/queries.sql), which run on SQLite without any setup.

## Run it

```bash
git clone https://github.com/kongshin/Gangseo-contest2023.git
cd Gangseo-contest2023
pip install -r requirements.txt

python scripts/run_analysis.py    # writes results/
python scripts/make_figures.py    # writes assets/
```

## Limitations

- **Equal weights are an assumption.** Nobody was asked how much a bus stop matters compared with a charger.
- **Entrances were checked on street view.** Recent changes may be missing, and 95 entrances were not visible.

## Repository

```text
siting/        grid scoring, candidate selection, SQLite queries
scripts/       prepare data, run the analysis, draw the figures
sql/           schema and queries for the population tables
data/          cleaned public data (see data/README.md)
results/       scores of all cells, candidates, recommended stores
report/        result report (PDF and LaTeX)
```

## License

The code is released under the [MIT License](LICENSE). The files in [`data/`](data/README.md) keep the terms of their sources.

---

*Original work: July 2023. Repository cleaned up in January 2027.*
