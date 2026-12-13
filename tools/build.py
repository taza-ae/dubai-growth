#!/usr/bin/env python3
"""Build every table in data/ from the open source files. Python 3.8+, standard library only.

    python tools/build.py --permits "dl/building_permits_*.csv.gz" --kml dl/community_*.kml.gz

Sources (all on the Dubai Data portal, https://data.dubai/):
  * Dubai Statistics Center / Dubai Data and Statistics Establishment, dataset 2123655
    "Estimated Population by Community". Fetched from the portal's public JSON endpoint when --dsc is not given.
  * Dubai Municipality "Building Permits" (building_permits_*.csv.gz, one or more parts).
  * Dubai Municipality "Community" layer (community_*.kml.gz): names and a centroid point per community.
    Only the centroid is kept; no boundary is written.
  * taza-ae/dubai-area-names data/areas.csv, area-communities.csv, master-communities.csv: the DLD area for each
    DM community number, and the master communities (JVC, Arjan, Motor City...) that make up most of that area.

The permit rows are read and counted in memory. No row, and no column other than the counts, is written out.
"""
import argparse, csv, glob, gzip, io, json, os, re, sys, urllib.request
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
DSC_URL = 'https://data.dubai/o/dda/data-services/dataset-metadata?datasetId=2123655&download=true'
NAMES_URL = 'https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/'
KNOWN_AS_SHARE = 0.25   # a master community "names" a DLD area when it holds at least this share of the area's records
YEARS_POP = list(range(2018, 2026))
YEARS_PERMIT = list(range(2018, 2027))

# application_type_english -> class. Everything else that carries a permit date is counted as "other".
NEW = {'Final-New Building'}
ALTER = {'Final-Adjustment/Addition',
         'Adjustment and Addition Permit Simple (Consultant, contractor)',
         'Adjustment and Addition Permit Simple (Owners)'}
DEMOL = {'Building Demolition Permit'}
VILLA = {'Private Villa', 'Investment Villa'}
TOWER = {'Multi Storey'}


def opener(path):
    return gzip.open(path, 'rt', encoding='utf-8', newline='') if path.endswith('.gz') else open(path, encoding='utf-8', newline='')


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'dubai-growth-build/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def write(name, header, rows):
    os.makedirs(DATA, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    new = buf.getvalue().encode('utf-8')
    path = os.path.join(DATA, name)
    if not os.path.exists(path) or open(path, 'rb').read() != new:   # write only when changed
        open(path, 'wb').write(new)
    print(f'{name}: {len(rows)} rows')


def clean(s):
    return re.sub(r'\s+', ' ', (s or '').replace('‏', '').replace('‎', '')).strip()


# ---------------------------------------------------------------- population
def population(dsc_path, known):
    raw = open(dsc_path, 'rb').read() if dsc_path else fetch(DSC_URL)
    rows = json.loads(raw)['data']
    by = defaultdict(dict)
    names = defaultdict(dict)          # code -> year -> (en, ar)
    for r in rows:
        code = str(r['Code']).strip()
        y = int(r['Year'])
        by[code][y] = int(r['Value'])
        names[code][y] = (clean(r['Sector & Community']), clean(r['القطاع و المنطقة']))
    out = []
    for code in sorted(by, key=int):
        latest = max(names[code])
        en, ar = names[code][latest]
        alt = sorted({n[0] for n in names[code].values()} - {en})
        vals = [by[code].get(y, '') for y in YEARS_POP]
        p18, p25 = by[code].get(2018), by[code].get(2025)
        ch = p25 - p18 if p18 is not None and p25 is not None else ''
        pct = round(100 * (p25 - p18) / p18, 1) if p18 and p25 is not None else ''
        out.append([int(code), int(code[0]), en, ar, '; '.join(alt), known.get(int(code), '')] + vals + [ch, pct])
    write('population_by_community.csv',
          ['community_no', 'sector_no', 'name_en', 'name_ar', 'name_en_other_spellings', 'known_as']
          + [f'pop_{y}' for y in YEARS_POP] + ['change_2018_2025', 'change_pct_2018_2025'], out)
    tot = [[y, sum(v.get(y, 0) for v in by.values()), sum(1 for v in by.values() if y in v)] for y in YEARS_POP]
    write('population_totals.csv', ['year', 'population', 'communities'], tot)
    return {int(c): names[c][max(names[c])] for c in by}


# ---------------------------------------------------------------- communities (names + centroid)
def communities(kml_path, dsc_names):
    txt = opener(kml_path).read()
    out = {}
    for pm in re.findall(r'<Placemark.*?</Placemark>', txt, re.S):
        sd = dict(re.findall(r'<SimpleData name="(\w+)">(.*?)</SimpleData>', pm, re.S))
        no = int(float(sd['COMM_NUM']))
        rings = []
        for poly in re.findall(r'<outerBoundaryIs>.*?<coordinates>(.*?)</coordinates>', pm, re.S):
            pts = [tuple(map(float, p.split(',')[:2])) for p in poly.split()]
            rings.append(pts)
        # area-weighted centroid over all outer rings (shoelace); only the point is kept
        A = cx = cy = 0.0
        for pts in rings:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                c = x0 * y1 - x1 * y0
                A += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
        if abs(A) < 1e-12:
            continue
        lon, lat = cx / (3 * A), cy / (3 * A)
        prev = out.get(no)
        a = abs(A) / 2
        if prev and prev[4] >= a:       # a number split over two placemarks: keep the larger part's centre
            continue
        out[no] = [no, clean(sd.get('CNAME_E')), clean(sd.get('CNAME_A')), round(lon, 4), round(lat, 4), a]
    rows = []
    for no in sorted(set(out) | set(dsc_names)):
        if no in out:
            _, en, ar, lon, lat, _ = out[no]
        else:
            en, ar, lon, lat = '', '', '', ''
        den, dar = dsc_names.get(no, ('', ''))
        rows.append([no, int(str(no)[0]), en, ar, den, dar, lon, lat, 1 if no in dsc_names else 0])
    write('communities.csv', ['community_no', 'sector_no', 'dm_name_en', 'dm_name_ar', 'dsc_name_en', 'dsc_name_ar',
                              'centroid_lon', 'centroid_lat', 'in_population_table'], rows)
    return {r[0]: (r[2] or r[4], r[3] or r[5]) for r in rows}


# ---------------------------------------------------------------- permits
def permits(paths, names):
    c = defaultdict(Counter)
    seen = set()
    skipped = Counter()
    for path in paths:
        for r in csv.DictReader(opener(path)):
            aid = r['application_id']
            if aid in seen:
                skipped['duplicate application_id'] += 1
                continue
            seen.add(aid)
            d = r['permit_date'] or ''
            if not d:
                skipped['no permit_date'] += 1
                continue
            y = int(d[:4])
            if y not in YEARS_PERMIT:
                skipped['permit year outside 2018-2026'] += 1
                continue
            parcel = r['parcel_id'].split('.')[0]
            if len(parcel) < 6:
                skipped['parcel id too short'] += 1
                continue
            no = int(parcel[:3])          # DM parcel numbers start with the community number
            t = r['application_type_english']
            k = c[(no, y)]
            k['all_permits'] += 1
            if t in NEW:
                k['new_building_permits'] += 1
                bt = r['building_type']
                k['new_villa_permits' if bt in VILLA else 'new_multistorey_permits' if bt in TOWER else 'new_other_permits'] += 1
                try:
                    k['new_buildings'] += int(float(r['building_count'] or 0))
                except ValueError:
                    pass
            elif t in ALTER:
                k['alteration_permits'] += 1
            elif t in DEMOL:
                k['demolition_permits'] += 1
            else:
                k['other_permits'] += 1
    cols = ['new_building_permits', 'new_villa_permits', 'new_multistorey_permits', 'new_other_permits',
            'new_buildings', 'alteration_permits', 'demolition_permits', 'other_permits', 'all_permits']
    rows = []
    for (no, y) in sorted(c):
        en, ar = names.get(no, ('', ''))
        rows.append([no, en, ar, y] + [c[(no, y)][k] for k in cols])
    write('permits_by_community_year.csv', ['community_no', 'name_en', 'name_ar', 'year'] + cols, rows)
    yr = defaultdict(Counter)
    for (no, y), k in c.items():
        yr[y].update(k)
    write('permits_by_year.csv', ['year'] + cols, [[y] + [yr[y][k] for k in cols] for y in sorted(yr)])
    print('skipped:', dict(skipped))


# ---------------------------------------------------------------- crosswalk
def read_names(folder, name):
    if folder:
        return open(os.path.join(folder, name), encoding='utf-8').read()
    return fetch(NAMES_URL + name).decode('utf-8')


def known_as(folder):
    """DM community no -> 'Jumeirah Village Circle; ...' from the dubai-area-names tables."""
    areas = list(csv.DictReader(io.StringIO(read_names(folder, 'areas.csv'))))
    links = list(csv.DictReader(io.StringIO(read_names(folder, 'area-communities.csv'))))
    mc = {r['slug']: r['name_en'] for r in csv.DictReader(io.StringIO(read_names(folder, 'master-communities.csv')))}
    by_area = defaultdict(list)
    for r in links:
        if float(r['share_of_area_records']) >= KNOWN_AS_SHARE:
            by_area[r['area_slug']].append((-float(r['share_of_area_records']), mc[r['community_slug']]))
    area_name = {r['slug']: r['name_en'].lower() for r in areas}
    # a master community that only repeats the area's own name (Business Bay -> Business Bay) adds nothing
    area_known = {a: [n for _, n in sorted(v) if n.lower() != area_name.get(a)] for a, v in by_area.items()}
    comm = defaultdict(list)
    for r in areas:
        if r['dm_community_no']:
            for n in area_known.get(r['slug'], []):
                if n not in comm[int(r['dm_community_no'])]:
                    comm[int(r['dm_community_no'])].append(n)
    return areas, area_known, {k: '; '.join(v) for k, v in comm.items()}


def crosswalk(areas, area_known, names):
    rows = []
    for r in areas:
        if not r['dm_community_no']:
            continue
        no = int(r['dm_community_no'])
        en, ar = names.get(no, ('', ''))
        rows.append([no, en, ar, int(r['dld_area_id']), r['slug'], r['name_en'], r['name_ar'],
                     '; '.join(area_known.get(r['slug'], []))])
    rows.sort(key=lambda x: (x[0], x[3]))
    write('crosswalk_community_area.csv', ['community_no', 'community_name_en', 'community_name_ar',
                                           'dld_area_id', 'area_slug', 'area_name_en', 'area_name_ar',
                                           'known_as'], rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dsc', help='saved JSON of dataset 2123655 (fetched when absent)')
    ap.add_argument('--permits', required=True, help='glob of building_permits_*.csv(.gz)')
    ap.add_argument('--kml', required=True, help='community_*.kml(.gz)')
    ap.add_argument('--names', help='folder with the dubai-area-names data/ tables (fetched when absent)')
    a = ap.parse_args()
    paths = sorted(glob.glob(a.permits))
    if not paths:
        sys.exit('no permit files match ' + a.permits)
    areas, area_known, known = known_as(a.names)
    dsc_names = population(a.dsc, known)
    names = communities(a.kml, dsc_names)
    permits(paths, names)
    crosswalk(areas, area_known, names)


if __name__ == '__main__':
    main()
