# %% [markdown]
# # Dubai growth: starter notebook
#
# Residents of every Dubai community at year end (Dubai Statistics Center estimates) and the building permits Dubai
# Municipality issued in each of them, joined to the names people use on the market. Arranged by
# [Taza](https://taza.ae/) from open data on the Dubai Data portal.
#
# [Taza](https://taza.ae/): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
#
# GitHub: [taza-ae/dubai-growth](https://github.com/taza-ae/dubai-growth) ·
# Area names in English and Arabic: [taza-ae/dubai-area-names](https://github.com/taza-ae/dubai-area-names) ·
# Home prices and rents in these communities: [taza.ae](https://taza.ae/)
#
# *Permit counts cover Dubai Municipality permits only: areas permitted by other authorities (Dubai Development
# Authority, Trakhees and others) show near zero although they are building.*

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 160)
CREDIT = "Source: Taza (https://taza.ae), dubai-growth. Population: Dubai Statistics Center; permits: Dubai Municipality."


def table(name):
    """Find a CSV of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return pd.read_csv(hits[0])
    return pd.read_csv(f"https://raw.githubusercontent.com/taza-ae/dubai-growth/v1.0.0/data/{name}")


pop = table("population_by_community.csv")
totals = table("population_totals.csv")
permits = table("permits_by_community_year.csv")
city_permits = table("permits_by_year.csv")

years = sorted(int(c[4:]) for c in pop.columns if c.startswith("pop_") and c[4:].isdigit())
first, last = years[0], years[-1]
counts = [f"pop_{y}" for y in years] + [f"change_{first}_{last}"]
pop[counts] = pop[counts].astype("Int64")  # whole numbers; empty where a community has no figure that year
print(f"{len(pop)} communities, residents {first}–{last}; permits {city_permits.year.min()}–{city_permits.year.max()}")
totals

# %% [markdown]
# ## Dubai's residents, year by year

# %%
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.plot(totals["year"], totals["population"] / 1e6, color="#0f3b5f", linewidth=2.5, marker="o")
for _, r in totals.iterrows():
    ax.annotate(f"{r.population / 1e6:.2f}", (r.year, r.population / 1e6), xytext=(0, 7), textcoords="offset points",
                ha="center", fontsize=8)
ax.set_ylabel("Residents at year end, million")
ax.set_title("Dubai population (Dubai Statistics Center estimates)")
ax.set_xticks(totals["year"])
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, CREDIT, fontsize=7, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Fastest-growing communities
#
# Among communities that already had at least 5,000 residents in the first year: a community that starts from a
# few dozen people is new rather than fast-growing. `known_as` is the name buyers and tenants use.

# %%
a, b = f"pop_{first}", f"pop_{last}"
fast = pop[pop[a] >= 5000].nlargest(15, f"change_pct_{first}_{last}")
fast[["community_no", "name_en", "known_as", a, b, f"change_pct_{first}_{last}"]].reset_index(drop=True)

# %% [markdown]
# Ranked by people added instead:

# %%
pop.nlargest(10, f"change_{first}_{last}")[["community_no", "name_en", "known_as", a, b, f"change_{first}_{last}"]].reset_index(drop=True)

# %% [markdown]
# ## New-building permits by year
#
# Dubai Municipality permits only. The latest year runs to the release date (see `CHANGELOG.md`).

# %%
fig, ax = plt.subplots(figsize=(8, 4))
bottom = 0
for col, label, color in [
    ("new_villa_permits", "Villas", "#0f3b5f"),
    ("new_multistorey_permits", "Multi-storey", "#1f7a8c"),
    ("new_other_permits", "Other", "#9fd8cf"),
]:
    ax.bar(city_permits["year"], city_permits[col], bottom=bottom, color=color, label=label)
    bottom = bottom + city_permits[col]
ax.set_ylabel("New-building permits")
ax.set_title("New-building permits issued by Dubai Municipality", pad=24)
ax.set_xticks(city_permits["year"], [str(y) for y in city_permits["year"][:-1]] + [f"{city_permits['year'].iloc[-1]}*"])
ax.set_xlabel("* to the release date")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, CREDIT, fontsize=7, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Where the new villas are permitted
#
# New villa permits in the last three full years per 1,000 residents of the community (communities with 3,000+
# residents). A low figure does not mean little building where another authority issues the permits.

# %%
full = sorted(y for y in city_permits["year"] if y <= last)[-3:]
v = permits[permits["year"].isin(full)].groupby("community_no")["new_villa_permits"].sum()
df = pop[pop[b] >= 3000].set_index("community_no").join(v).fillna({"new_villa_permits": 0})
df["villa_permits_per_1000"] = (df["new_villa_permits"] / df[b] * 1000).round(1)
print("Years:", full)
df.nlargest(10, "villa_permits_per_1000")[["name_en", "known_as", b, "new_villa_permits", "villa_permits_per_1000"]]

# %% [markdown]
# ## Join to Dubai Land Department areas
#
# `crosswalk_community_area.csv` links each Dubai Municipality community number to the Dubai Land Department area
# that sales and rent records use, so these figures can sit beside prices and rents.

# %%
cw = table("crosswalk_community_area.csv")
pop.merge(cw[["community_no", "area_name_en", "area_slug"]], on="community_no").nlargest(10, b)[
    ["community_no", "name_en", "area_name_en", "area_slug", b]
].reset_index(drop=True)

# %% [markdown]
# ## Next steps
#
# - Every spelling of a Dubai area name, mapped to one id: [dubai-area-names](https://github.com/taza-ae/dubai-area-names).
# - Yield after the service charge by area: [dubai-net-rental-yields](https://github.com/taza-ae/dubai-net-rental-yields).
# - What homes cost and rent in any of these communities, building by building: [taza.ae](https://taza.ae/).
#
# **Credit:** Source: Taza (https://taza.ae), dubai-growth. Population: Dubai Statistics Center; permits: Dubai
# Municipality. Tables under the Dubai Open Data Licence.
