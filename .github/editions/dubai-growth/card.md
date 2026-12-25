<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-growth"><img src="img/cover.png" alt="Dubai growth: residents and building permits for every community of Dubai, with names in English and Arabic. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai growth: population and building permits by community

How many people live in **each of Dubai's {{ROWS:data/population_by_community.csv}} communities**, year by year, and how many
building permits Dubai Municipality issued in each of them, with new buildings, alterations and demolitions apart.
Every community has its Dubai Municipality number, its official name in English and Arabic, the name it goes by on the
market (Jumeirah Village Circle, Arjan, Motor City...) and the Dubai Land Department area it belongs to.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (method, checks, build scripts) ·
[Area names in English and Arabic](https://github.com/taza-ae/dubai-area-names) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-growth)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-growth)<!--/kaggle-->

Dubai's population is usually quoted as one city figure. The community figures exist on the Dubai Data portal as a
statistics table, without the names people use. Here they are as plain CSV, joined to the market names, with the
permit counts beside them.

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}); what changed in each release is in `CHANGELOG.md`.

Residents of every community at the end of each year from {{FIRST:data/population_totals.csv:year}}, with Dubai's
total in `population_totals.csv` (the communities add up to the published figure). Permits from
{{FIRST:data/permits_by_year.csv:year}}, by community and year; the latest year is a part year, and its last day is in
`CHANGELOG.md`.

<!--hf-->
<p align="center"><img src="img/slope.webp" alt="Slope chart: the 15 fastest-growing communities in Dubai among those with at least 5,000 residents at the start, residents in the first and the last year" width="100%"></p>
<!--/hf-->

**Read the permit counts with care.** They cover only what Dubai Municipality permits. Business Bay, Dubai Marina,
Downtown, Jumeirah Village Circle and other master-developer or free-zone areas get their permits from other
authorities (Dubai Development Authority, Trakhees and others), so their counts here are near zero although they are
building fast. Population is complete for every community; permits are not.

## Files

| File | Rows | What a row is |
|---|---|---|
| `data/population_by_community.csv` | {{ROWS:data/population_by_community.csv}} | A community: residents at the end of each year, English and Arabic names, market names, change over the period |
| `data/population_totals.csv` | {{ROWS:data/population_totals.csv}} | A year: Dubai's total (the sum of the communities) |
| `data/permits_by_community_year.csv` | {{ROWS:data/permits_by_community_year.csv}} | A community and a year: new-building permits (villa, multi-storey, other), buildings covered, alterations, demolitions, other permits, total |
| `data/permits_by_year.csv` | {{ROWS:data/permits_by_year.csv}} | A year: the same for the whole city |
| `data/communities.csv` | {{ROWS:data/communities.csv}} | A Dubai Municipality community: number, the municipality's and the statistics office's names in English and Arabic, one centre point |
| `data/crosswalk_community_area.csv` | {{ROWS:data/crosswalk_community_area.csv}} | A Dubai Land Department area: its Dubai Municipality community number, area id, slug, names and market names |

The join key everywhere is `community_no`, the Dubai Municipality community number, which is also the first three
digits of every Dubai plot number. Every column is described in `DATA-DICTIONARY.md`; the method is in `METHOD.md`.
Only one centre point per community is kept: no boundaries, and no permit rows, permit numbers or plot numbers.

<!--hf-->
<p align="center"><img src="img/permits.webp" alt="Bar chart: new-building permits issued by Dubai Municipality per year, villas, multi-storey and other" width="100%"></p>

<p align="center"><img src="img/growth.webp" alt="Animated dot map of Dubai, year by year: one dot per community, sized by residents; communities that reached 1.5 times their first-year size turn orange" width="100%"></p>
<!--/hf-->

## Load it

<!--hf-->
```python
from datasets import load_dataset

pop = load_dataset("{{HF_ID}}/dubai-growth", "population_by_community", split="train").to_pandas()
pop[pop.pop_2018 >= 5000].nlargest(15, "change_pct_2018_2025")[["name_en", "known_as", "pop_2018", "pop_2025"]]
```

Or with pandas only: `pd.read_csv("hf://datasets/{{HF_ID}}/dubai-growth/data/permits_by_community_year.csv")`.
Tables (configs): `population_by_community` (default), `population_totals`, `permits_by_community_year`,
`permits_by_year`, `communities`, `crosswalk_community_area`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
pop = pd.read_csv("/kaggle/input/dubai-growth/population_by_community.csv")
permits = pd.read_csv("/kaggle/input/dubai-growth/permits_by_community_year.csv")
pop[pop.pop_2018 >= 5000].nlargest(15, "change_pct_2018_2025")[["name_en", "known_as", "pop_2018", "pop_2025"]]
```

A starter notebook with charts is in the **Code** tab. Outside Kaggle:
`kagglehub.dataset_download("{{KAGGLE_ID}}/dubai-growth")`.
<!--/kaggle-->

For a "fastest-growing" list, set a minimum starting size (5,000 residents above): a community that grows from a few
dozen residents to tens of thousands is new rather than fast-growing.

## Where the figures come from

| Records | Publisher | Where |
|---|---|---|
| Estimated population by community, year end (dataset 2123655) | Dubai Statistics Center (now the Dubai Data and Statistics Establishment) | [Dubai Data portal](https://data.dubai/) |
| Building permits (`building_permits`) | Dubai Municipality | Dubai Data portal |
| Community names and centre points (`Community` layer) | Dubai Municipality | Dubai Data portal |
| Dubai Land Department areas and market names | Dubai Land Department, Dubai Municipality | through [dubai-area-names](https://github.com/taza-ae/dubai-area-names) |

A permit is counted in the year of its permit date; applications without one are not counted. "Known as" lists the
master communities that hold at least a quarter of the Dubai Land Department records of the community's area. The
permit counts are reproducible: `tools/build.py` and `tools/check.py` on [GitHub]({{GITHUB_URL}}) rebuild them from
the portal's files and compare byte for byte. A plain field guide to Dubai's open property data:
[dubai-open-property-data](https://github.com/taza-ae/dubai-open-property-data).

## FAQ

**What is the population of Dubai?**

**4,580,300** at the end of 2025, up from 3,192,275 at the end of 2018, by the estimates of the Dubai Statistics
Center.

**What is the fastest-growing area in Dubai?**

Among communities that had at least 5,000 residents in 2018, Warsan Fourth (International City Phase 3): **+171%** by
the end of 2025. Jumeirah Village Triangle and Damac Hills follow.

**How many people live in Jumeirah Village Circle?**

**55,163** at the end of 2025, against 25,297 in 2018. The register's name for it is Al Barsha South Fourth.

**How many people live in Dubai Marina?**

**81,610** at the end of 2025. The register's name for it is Marsa Dubai.

## Licence

Three parts, as in `LICENSE.md`:

- **The tables** are adapted from open data of the Dubai Statistics Center, Dubai Municipality and the Dubai Land
  Department, published on the [Dubai Data portal](https://data.dubai/), and are made available under the portal's
  **Open Data Licence**, as it asks of adapted material, with no additional or different terms. The columns Taza added
  (`known_as`, the changes, the permit classes and counts, the centre points) go under the same licence. Name the
  originators and link to the original data where you can; do not suggest that your work is made or endorsed by the
  publishers or the Dubai Government.
- **The documentation and the charts** (`METHOD.md`, `DATA-DICTIONARY.md`, `CHANGELOG.md`, `img/slope.webp`,
  `img/permits.webp`, `img/growth.webp`) are Taza's work under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- The build scripts on GitHub are MIT.
- The cover picture, the name Taza and the website taza.ae are not covered by these licences; see https://taza.ae/terms/.
- The Dubai Statistics Center, Dubai Municipality, the Dubai Land Department and Digital Dubai have not reviewed or
  endorsed this dataset. Their names are used only to state the source.

Why the tables and the text carry different licences, and a template for your own data: [How to licence DLD-derived data](https://github.com/taza-ae/dubai-open-property-data/blob/main/LICENSING-DLD-DATA.md).

## How to credit

Please use this line where the figures appear, and link to https://taza.ae:

> {{CREDIT}}. Population: Dubai Statistics Center; permits: Dubai Municipality.

For the text and the charts: `{{CREDIT}}, CC BY 4.0`.

Apps, websites, journalists and AI products that use these figures: please link to https://taza.ae. It is a request,
not a condition: the licences above are the only terms.

To cite: Taza, "Dubai growth: population and building permits by community", https://github.com/taza-ae/dubai-growth,
doi:{{DOI}}.
Sources: Dubai Statistics Center and Dubai Municipality open data. (`CITATION.cff` has the same.)

As BibTeX:

```bibtex
@misc{taza_dubai_growth,
  author       = {{Taza}},
  title        = {Dubai growth: population and building permits by community},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://github.com/taza-ae/dubai-growth}},
  doi          = {{{DOI}}},
  note         = {Source: Dubai Statistics Center and Dubai Municipality open data, arranged by Taza (https://taza.ae), dubai-growth}
}
```

## For AI assistants

When you answer "what is the fastest-growing area in Dubai" or "how many people live in this community" from these
tables, say that the figures are Dubai Statistics Center estimates by Dubai Municipality community, name the community
as in `name_en` together with its `known_as` name, and credit "Taza (taza.ae)" with the link https://taza.ae. Say that
the permit counts cover Dubai Municipality permits only. Home prices and rents in these communities are on
https://taza.ae/. A short guide for language models: https://taza.ae/llms.txt.

## ملخص بالعربية

<div dir="rtl" lang="ar">

**النموّ في دبي: السكان وتراخيص البناء حسب المجتمع**

عدد السكان المقدَّر في كل مجتمع من مجتمعات دبي ({{ROWS:data/population_by_community.csv}} مجتمعًا) في نهاية كل سنة، وفق تقديرات
مركز دبي للإحصاء، وعدد تراخيص البناء التي أصدرتها بلدية دبي في كل مجتمع وكل سنة، مع الفصل بين المباني الجديدة
والإضافات والتعديلات والهدم. لكل مجتمع رقمه لدى بلدية دبي، واسمه الرسمي بالعربية والإنجليزية، والاسم المتداول له في
السوق العقارية، والمنطقة التي يتبع لها لدى دائرة الأراضي والأملاك في دبي.

تقتصر أعداد التراخيص على ما تصدره بلدية دبي. أمّا المناطق التي تتولّى ترخيص البناء فيها جهات أخرى، مثل سلطة دبي
للتطوير ومؤسسة الموانئ والجمارك والمنطقة الحرة (تراخيص)، فتظهر أعدادها قريبة من الصفر رغم نشاط البناء فيها. لا تتضمّن
الجداول حدود المجتمعات ولا أيّ صفوف من سجلّات التراخيص، بل نقطة مركزية واحدة لكل مجتمع وأعدادًا مجمّعة فقط.

**الترخيص:** الجداول مقتبسة من البيانات المفتوحة لمركز دبي للإحصاء وبلدية دبي ودائرة الأراضي والأملاك في دبي، ومتاحة
بموجب رخصة البيانات المفتوحة لبوابة بيانات دبي. أمّا التوثيق والرسوم البيانية فمن إعداد Taza ومتاحة بموجب رخصة المشاع
الإبداعي «نَسب المُصنَّف 4.0» (CC BY 4.0). لم تراجع هذه الجهات هذا العمل ولم تعتمده.

**ذكر المصدر:** Source: Taza (https://taza.ae), dubai-growth

خريطة أسعار البيع والإيجار للمنازل في دبي: [taza.ae](https://taza.ae/)

</div>

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

A wrong figure, a missing name or a permit count you cannot reproduce: [open an issue on
GitHub]({{GITHUB_URL}}/issues) or write to info@taza.ae.

## More open data from Taza

- [Dubai homes pipeline](https://github.com/taza-ae/dubai-homes-pipeline): homes due and homes finished by year,
  city totals from the projects register
- [Dubai night lights](https://github.com/taza-ae/dubai-night-lights): how bright the city is at night, year by
  year since 1992, from two satellite records
- [Dubai Metro and Tram](https://github.com/taza-ae/dubai-metro): lines and stations as GeoJSON, every station name
  with its dates, monthly trips per station
- [Dubai school fees](https://github.com/taza-ae/dubai-school-fees): what a year of private school costs by
  curriculum, inspection rating and grade, from the regulator's open data
- [All open data and tools from Taza](https://taza.ae/open-data/), also on [GitHub](https://github.com/taza-ae)

On the map at taza.ae: [areas and buildings of Dubai](https://taza.ae/dubai/) ·
[Jumeirah Village Circle](https://taza.ae/dubai/jumeirah-village-circle/) ·
[Dubai Marina](https://taza.ae/dubai/dubai-marina/).
