# Method

How each table in `data/` is made. Everything is done by `tools/build.py` (Python standard library only) and checked by
`tools/check.py`.

## Population

- **Source:** Dubai Statistics Center (from 2025 the Dubai Data and Statistics Establishment), *Estimated Population by
  Community*, dataset 2123655 on the Dubai Data portal. The portal serves it as one JSON table: community code, English
  and Arabic name, year, value. `build.py` reads it from
  `https://data.dubai/o/dda/data-services/dataset-metadata?datasetId=2123655&download=true` (or from a saved copy with
  `--dsc`).
- **Years:** 2018 to 2025, year-end estimates. The table holds every community, also those with a handful of residents.
- **Community code:** the Dubai Municipality community number (`community_no`). It is the same number as in Dubai
  Municipality's community layer and in its building and permit records.
- **Names:** the statistics table spells some names differently from year to year (`REGA AL BUTEEN` and
  `RIGGAT AL BUTEEN`). `name_en` and `name_ar` are the spelling of the latest year; earlier spellings are kept in
  `name_en_other_spellings`. The Dubai Municipality spelling is in `communities.csv`.
- **Totals:** the communities of each year add up to the published Dubai figure. The 2022 and 2023 sums (3,718,000 and
  3,974,300) are the statistics office's current series, which was revised with its new measurement methods; older
  press releases gave lower figures for those two years. 2018–2021, 2024 and 2025 equal the figures published at the
  time.
- **Communities 916 and 918** (Al Yufrah 2 and 3) have figures up to 2022 only; from 2023 the table has 224 communities.
- **Change:** `change_2018_2025` is people added; `change_pct_2018_2025` is the change in percent of 2018, empty when
  2018 is zero. For a "fastest-growing" list, use a minimum 2018 size (the README uses 5,000): a community that grows
  from 68 to 27,971 residents is new rather than fast-growing.

## Market names ("known as")

The statistics office uses Dubai Municipality's official community names (Al Barsha South Fourth). Buyers and tenants
use master-community names (Jumeirah Village Circle). `known_as` comes from the open
[`dubai-area-names`](https://github.com/taza-ae/dubai-area-names) tables:

1. `areas.csv` gives the Dubai Land Department (DLD) area for each DM community number.
2. `area-communities.csv` gives, for each DLD area, the master communities found in its DLD records and their share.
3. A master community is listed when it holds at least 25% of the area's records, largest first. A name that only
   repeats the area's own name (Business Bay) is left out.

Many communities have no master community above 25% (older districts such as Al Karama). Their `known_as` is empty.

## Building permits

- **Source:** Dubai Municipality, *Building Permits* (`building_permits`, two CSV parts, 1,556,283 applications in the
  release loaded 26.10.2026).
- **What is counted:** an application counts as a permit when it has a `permit_date`; the year is the year of
  `permit_date`. Applications without a permit date (returned, cancelled before issue, pending) are not counted.
  A permit later cancelled still counts in the year it was issued.
- **Community:** the first three digits of `parcel_id`. Dubai plot numbers begin with the community number; this was
  checked against Dubai Municipality's building register, where all 529,894 rows with a seven-digit plot number agree
  with their `community_no`.
- **Kinds** (`application_type_english`):
  - new building: `Final-New Building`; split by `building_type` into villa (`Private Villa`, `Investment Villa`),
    multi-storey (`Multi Storey`) and other (public, industrial, floor-area-ratio and blank). `new_buildings` is the sum
    of `building_count` on those permits;
  - alteration: `Final-Adjustment/Addition` and the two `Adjustment and Addition Permit Simple` types;
  - demolition: `Building Demolition Permit`;
  - other: every other type with a permit date (decor, fencing, signboards, temporary occupation, gate levels...).
  Preliminary approvals (`Preliminary-New Building`) have no permit date and are not counted.
- **Coverage:** Dubai Municipality permits buildings in the communities it plans. Areas under other planning
  authorities (Dubai Development Authority for Business Bay, Downtown, Dubai Marina, JVC and others; Trakhees for
  Ports, Customs and Free Zone areas; and others) are permitted elsewhere, so their counts here are near zero. A low
  permit count is therefore not evidence of little building.
- **2026** runs to the release date, 26.10.2026.
- **Privacy:** the permit file has no columns with names, but the related Dubai Municipality project files name owners,
  consultants and contractors. Only counts are published here; no permit row, permit number, plot number or project
  number is written out.
- **Unnamed numbers:** a few permit plot numbers start with a number that is not a community in the DM layer (888);
  they keep their number with an empty name.

## Community names and centre points

`communities.csv` lists every community number in the DM *Community* layer or in the population table, with both
spellings. The centre point is the area-weighted centroid of the community's outline, rounded to four decimals
(about 10 m). Only that point is kept; the outlines are not published. For a community made of several pieces, the
point is the centre of the largest piece.

## Crosswalk to Dubai Land Department areas

`crosswalk_community_area.csv` has one row per DLD area that has a DM community number in `dubai-area-names`
(232 rows). It is the same link as `dm_community_no` in that repository, so the two repositories agree. A DM community
can match more than one DLD area. Six DLD areas carry a DM number that is not a community in the DM layer
(301, 451, 500, 600, 888, 900); they are kept with empty community names. DLD areas without a DM number are not listed.
