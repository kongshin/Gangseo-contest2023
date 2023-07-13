"""Draw the maps and charts used in the README and the report."""

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch, PathPatch
from matplotlib.path import Path
from scipy.stats import gaussian_kde

from _path import ROOT
from run_analysis import analyse
from siting import database
from siting.scoring import CELL, CRITERIA, load_points
from siting.selection import TOP_CELLS

ASSETS, DATA = ROOT / "assets", ROOT / "data"
INK, GREY, LAND, EDGE = "#1B2A38", "#6B7A88", "#F1F4F6", "#B9C4CD"
TEAL, ORANGE = "#0B6E75", "#E4572E"
CLUSTERS = ["#0072B2", "#B23A8E", "#D55E00", "#00795A", "#5B3E96"]
MARKERS = ["o", "s", "D", "^", "P"]
SCORE = LinearSegmentedColormap.from_list("score", ["#EEF4F4", "#A9D5D2", "#3E9FA3", "#0B6E75", "#063B45"])
HEAT = LinearSegmentedColormap.from_list("heat", ["#FFF6E9", "#FDC77E", "#F2803F", "#C2342B", "#6A1230"])
TITLES = {"bus_score": "Bus stops", "charger_score": "Wheelchair chargers",
          "facility_score": "Welfare facilities", "resident_score": "Disabled residents",
          "subway_score": "Subway access"}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK,
    "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": EDGE, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": GREY, "ytick.color": INK, "legend.frameon": False,
    "savefig.dpi": 200, "savefig.facecolor": "white",
})


def save(fig, name):
    fig.savefig(ASSETS / f"{name}.png")
    plt.close(fig)


def outline(districts):
    """District border without the slivers between neighbouring polygons."""
    return districts.union_all().buffer(15).buffer(-15)


def base_map(ax, districts, fill=LAND, line="white", width=0.9):
    districts.plot(ax=ax, color=fill, edgecolor=line, linewidth=width, zorder=1)
    gpd.GeoSeries([outline(districts)]).boundary.plot(ax=ax, color=GREY, linewidth=0.9, zorder=3)
    ax.set_axis_off()


def scale_bar(ax, length=2000):
    left, right = ax.get_xlim()
    bottom, top = ax.get_ylim()
    x, y = left + 0.03 * (right - left), bottom + 0.06 * (top - bottom)
    ax.plot([x, x + length], [y, y], color=INK, lw=2, solid_capstyle="butt")
    ax.text(x + length / 2, y + 0.015 * (top - bottom), f"{length // 1000} km", ha="center", fontsize=8)


def picked(stores):
    review = pd.read_csv(DATA / "site_review.csv")
    return stores.merge(review, on="store_id").sort_values("cluster")


def result_map(grid, districts, stores):
    fig, ax = plt.subplots(figsize=(10, 6.7), layout="constrained")
    base_map(ax, districts, line=EDGE)
    grid.plot("score", ax=ax, cmap=SCORE, vmin=0, edgecolor="white", linewidth=0.35, zorder=2, legend=True,
              legend_kwds={"shrink": 0.45, "label": "Cell score (0 to 5 possible)", "pad": 0.0, "aspect": 26})
    districts.boundary.plot(ax=ax, color=GREY, linewidth=0.6, zorder=3)
    grid.nlargest(TOP_CELLS, "score").boundary.plot(ax=ax, color=INK, linewidth=1.1, zorder=4)
    for number, group in stores.groupby("cluster"):
        ax.scatter(group.geometry.x, group.geometry.y, s=30, marker=MARKERS[number - 1],
                   color=CLUSTERS[number - 1], edgecolor="white", linewidth=0.7, zorder=5)
    offsets = {146: (-250, 40), 231: (45, 112), 271: (60, 78), 300: (-190, -45), 192: (-190, -8)}
    for store in picked(stores).itertuples():
        color, point = CLUSTERS[store.cluster - 1], (store.geometry.x, store.geometry.y)
        ax.scatter(*point, s=240, marker="*", color=color, edgecolor="white", linewidth=1.1, zorder=7)
        ax.annotate(f"{store.cluster}  {store.brand} {store.name}", point, xytext=offsets[store.store_id],
                    textcoords="offset points", fontsize=9, fontweight="bold", color="white", zorder=8,
                    bbox={"boxstyle": "round,pad=0.35", "fc": color, "ec": "none"},
                    arrowprops={"arrowstyle": "-", "color": color, "lw": 1.3})
    handles = [Patch(fc="none", ec=INK, label="40 best cells"),
               Line2D([], [], marker="*", ls="", ms=13, color=GREY, label="Recommended store")]
    handles += [Line2D([], [], marker=m, ls="", color=c, label=f"Candidates, area {i}")
                for i, (m, c) in enumerate(zip(MARKERS, CLUSTERS), 1)]
    ax.legend(handles=handles, loc="upper right", fontsize=8.5)
    scale_bar(ax)
    save(fig, "result_map")


def steps(grid, districts, stores):
    """The four stages of the analysis as small maps."""
    everything = load_points(DATA / "stores.csv", "lon_source", "lat_source")
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.35), layout="constrained")
    for ax in axes:
        base_map(ax, districts)
    ax = axes[0]
    for flag, color, size, label in [(False, "#A7B3BD", 7, "No step seen, or not checked"), (True, ORANGE, 11, "Step at the entrance")]:
        part = everything[everything["has_step"] == flag]
        ax.scatter(part.geometry.x, part.geometry.y, s=size, color=color, lw=0, zorder=4, label=label)
    ax.legend(loc="lower left", fontsize=7.5, handletextpad=0.1, borderpad=0, bbox_to_anchor=(0, -0.02))
    grid.plot("score", ax=axes[1], cmap=SCORE, vmin=0, edgecolor="white", linewidth=0.1, zorder=2)
    best = grid.nlargest(TOP_CELLS, "score")
    best.plot(ax=axes[2], color="#7CC0BF", edgecolor="white", linewidth=0.4, zorder=2)
    axes[2].scatter(stores.geometry.x, stores.geometry.y, s=13, color=ORANGE, edgecolor="white", lw=0.4, zorder=5)
    for number, group in stores.groupby("cluster"):
        color = CLUSTERS[number - 1]
        hull = group.union_all().convex_hull.buffer(330)
        gpd.GeoSeries([hull]).plot(ax=axes[3], color=color, alpha=0.22, zorder=2)
        gpd.GeoSeries([hull]).boundary.plot(ax=axes[3], color=color, linewidth=1.2, zorder=4)
        axes[3].annotate(str(number), (hull.bounds[2], hull.bounds[3]), color=color, fontweight="bold", fontsize=10)
    for store in picked(stores).itertuples():
        axes[3].scatter(store.geometry.x, store.geometry.y, s=95, marker="*", color=CLUSTERS[store.cluster - 1],
                        edgecolor="white", lw=0.7, zorder=6)
    titles = ["1  Map 333 stores", "2  Score 536 cells", "3  Shortlist 24 stores", "4  Choose 1 per area"]
    for ax, title in zip(axes, titles):
        ax.set_title(title, color=TEAL)
    save(fig, "steps")


def clip_path(area):
    rings = [np.asarray(area.exterior.coords)] if area.geom_type == "Polygon" else \
        [np.asarray(p.exterior.coords) for p in area.geoms]
    codes = [np.r_[Path.MOVETO, np.full(len(r) - 2, Path.LINETO), Path.CLOSEPOLY] for r in rings]
    return Path(np.concatenate(rings), np.concatenate(codes))


def density(districts):
    """Where stores, bus stops, facilities and subway stations concentrate."""
    layers = [("Convenience stores", load_points(DATA / "stores.csv", "lon_source", "lat_source")),
              ("Bus stops", load_points(DATA / "bus_stops.csv")),
              ("Welfare facilities", load_points(DATA / "facilities.csv"))]
    area = outline(districts)
    left, bottom, right, top = districts.total_bounds
    xx, yy = np.meshgrid(np.linspace(left, right, 220), np.linspace(bottom, top, 220))
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.3), layout="constrained")
    for ax, (title, points) in zip(axes, layers):
        base_map(ax, districts, line=EDGE, width=0.5)
        xy = np.vstack([points.geometry.x, points.geometry.y])
        zz = gaussian_kde(xy, bw_method=0.2)(np.vstack([xx.ravel(), yy.ravel()])).reshape(xx.shape)
        shade = ax.contourf(xx, yy, zz, levels=np.linspace(0.08, 1, 12) * zz.max(), cmap=HEAT, zorder=2, extend="max")
        shade.set_clip_path(PathPatch(clip_path(area), transform=ax.transData))
        districts.boundary.plot(ax=ax, color="white", linewidth=0.5, zorder=3)
        inside = points[points.within(area)]
        ax.scatter(inside.geometry.x, inside.geometry.y, s=2.2, color=INK, lw=0, alpha=0.55, zorder=4)
        ax.set(xlim=(left - 200, right + 200), ylim=(bottom - 200, top + 200))
        ax.set_title(title)
    ax = axes[3]
    base_map(ax, districts, line=EDGE, width=0.5)
    stations = load_points(DATA / "stations.csv")
    stations = stations[stations.within(area.buffer(500))]
    for radius, color in [(500, "#BFE0DF"), (300, "#3E9FA3")]:
        ring = gpd.GeoSeries([stations.union_all().buffer(radius).intersection(area)])
        ring.plot(ax=ax, color=color, zorder=2)
    ax.scatter(stations.geometry.x, stations.geometry.y, s=9, color=INK, zorder=4)
    ax.set(xlim=(left - 200, right + 550), ylim=(bottom - 550, top + 200))
    ax.set_title("Subway stations, 300 m and 500 m")
    save(fig, "density")


def criteria_maps(grid, districts):
    fig, axes = plt.subplots(1, 5, figsize=(13, 2.75), layout="constrained")
    for ax, column in zip(axes, CRITERIA):
        grid.plot(column, ax=ax, cmap=SCORE, vmin=0, vmax=1, edgecolor="white", linewidth=0.1)
        districts.boundary.plot(ax=ax, color=GREY, linewidth=0.4)
        ax.set_title(TITLES[column])
        ax.set_axis_off()
    mappable = plt.cm.ScalarMappable(cmap=SCORE, norm=plt.Normalize(0, 1))
    fig.colorbar(mappable, ax=axes, shrink=0.75, label="Score", pad=0.01)
    save(fig, "criteria")


def demographics(districts):
    age, ratio = database.run("by_age"), database.run("ratio_by_district")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), layout="constrained", width_ratios=[1, 1.15])
    ax = axes[0]
    older = age["age_group"].isin(["60-69", "70-79", "80+"])
    bars = ax.bar(age["age_group"], age["people"], color=np.where(older, TEAL, "#B7CFD3"), width=0.74)
    ax.bar_label(bars, fmt="{:,.0f}", fontsize=8, padding=2)
    share = age.loc[older, "people"].sum() / age["people"].sum()
    ax.text(0.02, 0.9, f"{share:.0%} are 60 or older", transform=ax.transAxes, color=TEAL,
            fontsize=12, fontweight="bold")
    ax.set(title="Registered disabled residents by age", xlabel="Age", yticks=[])
    ax.spines["left"].set_visible(False)
    ax = axes[1]
    joined = districts.merge(ratio, on="district")
    joined["percent"] = 100 * joined["ratio"]
    joined.plot("percent", ax=ax, cmap=SCORE, vmin=0, edgecolor="white", linewidth=0.8, legend=True,
                legend_kwds={"shrink": 0.7, "label": "% of the population", "pad": 0.0, "aspect": 26})
    for row in joined.itertuples():
        point = row.geometry.representative_point()
        ax.text(point.x, point.y, f"{row.percent:.1f}", ha="center", va="center", fontsize=7,
                color="white" if row.percent > 4.5 else INK)
    ax.set_title("Physical, brain or visual disability by district")
    ax.set_axis_off()
    save(fig, "demographics")


def sites(districts, stores, reach=600):
    """Surroundings of each recommended store."""
    layers = [("Bus stop", "bus_stops", "#5B8DB8", "o", 24), ("Subway station", "stations", "#5B3E96", "s", 46),
              ("Welfare facility", "facilities", "#00795A", "^", 46), ("Wheelchair charger", "chargers", "#E0A100", "P", 60)]
    points = {name: load_points(DATA / f"{name}.csv") for _, name, *_ in layers}
    fig, axes = plt.subplots(1, 5, figsize=(13, 4.1), layout="constrained")
    for ax, store in zip(axes, picked(stores).itertuples()):
        x, y, color = store.geometry.x, store.geometry.y, CLUSTERS[store.cluster - 1]
        ax.set(xlim=(x - reach, x + reach), ylim=(y - reach, y + reach), xticks=[], yticks=[], aspect="equal",
               facecolor=LAND)
        districts.boundary.plot(ax=ax, color="white", linewidth=2.2, zorder=1)
        ax.add_patch(plt.Circle((x, y), CELL, fc=color, alpha=0.13, ec=color, lw=1, zorder=2))
        for _, name, tone, marker, size in layers:
            ax.scatter(points[name].geometry.x, points[name].geometry.y, s=size, color=tone, marker=marker,
                       edgecolor="white", lw=0.6, zorder=3)
        ax.scatter(x, y, s=330, marker="*", color=color, edgecolor="white", lw=1.2, zorder=5)
        ax.set(xlim=(x - reach, x + reach), ylim=(y - reach, y + reach), xlabel="", ylabel="", anchor="N")
        for spine in ax.spines.values():
            spine.set(visible=True, color=color, linewidth=1.6)
        ax.set_title(f"{store.cluster}  {store.brand}\n{store.name}", color=color, fontsize=10)
        for i, (label, value) in enumerate([("Ramp", store.ramp), ("Bell", store.call_bell), ("Kiosk", store.kiosk)]):
            yes = value == "yes"
            ax.add_patch(FancyBboxPatch((0.02 + 0.335 * i, -0.17), 0.29, 0.1, transform=ax.transAxes, clip_on=False,
                                        boxstyle="round,pad=0,rounding_size=0.03", lw=0.9, ec=color if yes else EDGE,
                                        fc=color if yes else "white"))
            ax.text(0.165 + 0.335 * i, -0.12, label, transform=ax.transAxes, ha="center", va="center", fontsize=8,
                    color="white" if yes else "#9AA6B1", fontweight="bold" if yes else "normal")
        ax.text(0.5, -0.26, f"{store.entrance}  |  cell score {store.score:.2f}", transform=ax.transAxes,
                ha="center", va="center", fontsize=8)
    handles = [Line2D([], [], marker=m, ls="", color=c, ms=7, label=label) for label, _, c, m, _ in layers]
    handles.append(Patch(fc="#DDE3E8", ec=GREY, label="300 m around the store"))
    fig.legend(handles=handles, loc="outside lower center", ncols=5, fontsize=8.5)
    save(fig, "sites")


if __name__ == "__main__":
    grid, districts, stores = analyse()
    result_map(grid, districts, stores)
    steps(grid, districts, stores)
    density(districts)
    criteria_maps(grid, districts)
    demographics(districts)
    sites(districts, stores)
    print("Saved six figures in assets/")
