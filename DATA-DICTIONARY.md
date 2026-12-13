# Data dictionary

All files: UTF-8 without BOM, comma-separated, header row, `\n` line ends. Empty cell = no value.

## `population_by_community.csv`

| Column | Type | Meaning |
|---|---|---|
| `community_no` | integer | Dubai Municipality community number (join key) |
| `sector_no` | integer | First digit of the community number (Dubai Municipality sector) |
| `name_en` | text | Community name in English, as the statistics office spells it in the latest year |
| `name_ar` | text | Community name in Arabic, same source |
| `name_en_other_spellings` | text | Earlier English spellings in the same table, `; `-separated |
| `known_as` | text | Master communities that hold 25% or more of the DLD records of the community's area, `; `-separated |
| `pop_2018` … `pop_2025` | integer | Estimated residents at year end |
| `change_2018_2025` | integer | `pop_2025 − pop_2018` |
| `change_pct_2018_2025` | number | Change in percent of 2018, one decimal; empty when 2018 is 0 |

## `population_totals.csv`

| Column | Type | Meaning |
|---|---|---|
| `year` | integer | Year |
| `population` | integer | Sum of all communities = Dubai's estimated population at year end |
| `communities` | integer | Communities with a figure that year |

## `permits_by_community_year.csv` and `permits_by_year.csv`

One row per community and year (2018–2026, 2026 to 26 October) with at least one permit; the city table has one row
per year.

| Column | Type | Meaning |
|---|---|---|
| `community_no` | integer | Dubai Municipality community number (first three digits of the plot number) |
| `name_en`, `name_ar` | text | Community name, Dubai Municipality spelling (statistics spelling where DM has none) |
| `year` | integer | Year of `permit_date` |
| `new_building_permits` | integer | `Final-New Building` permits |
| `new_villa_permits` | integer | of which private or investment villas |
| `new_multistorey_permits` | integer | of which multi-storey buildings |
| `new_other_permits` | integer | of which other building types |
| `new_buildings` | integer | Buildings covered by the new-building permits (sum of `building_count`) |
| `alteration_permits` | integer | Adjustment and addition permits |
| `demolition_permits` | integer | Building demolition permits |
| `other_permits` | integer | Every other permit type (decor, fencing, signboards and others) |
| `all_permits` | integer | All permits issued: new + alteration + demolition + other |

## `communities.csv`

| Column | Type | Meaning |
|---|---|---|
| `community_no` | integer | Dubai Municipality community number |
| `sector_no` | integer | First digit of the number |
| `dm_name_en`, `dm_name_ar` | text | Name in Dubai Municipality's community layer |
| `dsc_name_en`, `dsc_name_ar` | text | Name in the population table (latest year) |
| `centroid_lon`, `centroid_lat` | number | Centre point of the community, WGS 84, four decimals |
| `in_population_table` | 0/1 | 1 when the community has population figures |

## `crosswalk_community_area.csv`

| Column | Type | Meaning |
|---|---|---|
| `community_no` | integer | Dubai Municipality community number |
| `community_name_en`, `community_name_ar` | text | Community name (as in `communities.csv`); empty when the number is not a DM community |
| `dld_area_id` | integer | Dubai Land Department `area_id` |
| `area_slug` | text | Slug of the area in `dubai-area-names` |
| `area_name_en`, `area_name_ar` | text | DLD area name |
| `known_as` | text | Master communities that hold 25% or more of the area's DLD records, `; `-separated |
