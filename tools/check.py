#!/usr/bin/env python3
"""Check the tables in data/. Python 3.8+, standard library only.

    python tools/check.py                      # checks the committed tables
    python tools/check.py --permits "dl/building_permits_*.csv.gz" --kml dl/community_*.kml.gz
                                               # also rebuilds every table from the sources and compares byte for byte
"""
import argparse, csv, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
FILES = ['population_by_community.csv', 'population_totals.csv', 'communities.csv',
         'permits_by_community_year.csv', 'permits_by_year.csv', 'crosswalk_community_area.csv']

# Dubai population at year end as published by the Dubai Statistics Center (from 2025: Dubai Data and
# Statistics Establishment). 2018-2021: DSC statistical yearbooks; 2024-2025: WAM, 30.07.2026.
PUBLISHED = {2018: 3192275, 2019: 3355900, 2020: 3411200, 2021: 3478300, 2024: 4248200, 2025: 4580300}

# Words that mark a company or a person's name; none of them may appear in any table.
NAME_MARKS = re.compile(r'\b(L\.?L\.?C|LLC|FZ-?E|FZCO|CO\.|COMPANY|CONSULT\w*|CONTRACT\w*|ENGINEERING|'
                        r'ARCHITECT\w*|TRADING|EST\.|ESTABLISHMENT|MR\.|MRS\.|SHEIKH\s+\w+\s+BIN)\b', re.I)
ALLOWED_PLACE_WORDS = {'HADAEQ SHEIKH MOHAMMED BIN RASHID'}   # a place, not a person

errors = []


def err(msg):
    errors.append(msg)
    print('FAIL', msg)


def read(name):
    raw = open(os.path.join(DATA, name), 'rb').read()
    if raw.startswith(b'\xef\xbb\xbf'):
        err(f'{name}: has a BOM')
    return list(csv.DictReader(raw.decode('utf-8').splitlines()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--permits'); ap.add_argument('--kml'); ap.add_argument('--dsc'); ap.add_argument('--names')
    a = ap.parse_args()
    t = {f: read(f) for f in FILES}

    # 1. population: per-year sums equal the totals table and the published DSC totals
    pop = t['population_by_community.csv']
    years = [int(c[4:]) for c in pop[0] if c.startswith('pop_')]
    tot = {int(r['year']): int(r['population']) for r in t['population_totals.csv']}
    for y in years:
        s = sum(int(r[f'pop_{y}']) for r in pop if r[f'pop_{y}'] != '')
        if s != tot[y]:
            err(f'population {y}: communities sum {s} != totals table {tot[y]}')
        if y in PUBLISHED and s != PUBLISHED[y]:
            err(f'population {y}: {s} != published {PUBLISHED[y]}')
    ids = [r['community_no'] for r in pop]
    if len(ids) != len(set(ids)):
        err('population: duplicate community_no')
    if not all(re.search('[؀-ۿ]', r['name_ar']) for r in pop):
        err('population: a name_ar without Arabic letters')
    for r in pop:
        if r['change_2018_2025'] and int(r['change_2018_2025']) != int(r['pop_2025']) - int(r['pop_2018']):
            err(f"population {r['community_no']}: change does not add up")

    # 2. permits: city table = sum of community table; parts add up to the whole
    per = t['permits_by_community_year.csv']
    cols = [c for c in per[0] if c.endswith('_permits') or c == 'new_buildings']
    for y in t['permits_by_year.csv']:
        for c in cols:
            s = sum(int(r[c]) for r in per if r['year'] == y['year'])
            if s != int(y[c]):
                err(f"permits {y['year']} {c}: {s} != {y[c]}")
    for r in per:
        n = {c: int(r[c]) for c in cols}
        if n['new_villa_permits'] + n['new_multistorey_permits'] + n['new_other_permits'] != n['new_building_permits']:
            err(f"permits {r['community_no']} {r['year']}: new-build parts")
        if n['new_building_permits'] + n['alteration_permits'] + n['demolition_permits'] + n['other_permits'] != n['all_permits']:
            err(f"permits {r['community_no']} {r['year']}: classes do not add to all_permits")
    keys = [(r['community_no'], r['year']) for r in per]
    if len(keys) != len(set(keys)):
        err('permits: duplicate community-year')

    # 3. no person or company names; no shapes
    allowed_cols = {'population_by_community.csv', 'population_totals.csv', 'communities.csv',
                    'permits_by_community_year.csv', 'permits_by_year.csv', 'crosswalk_community_area.csv'}
    for f, rows in t.items():
        assert f in allowed_cols
        for c in rows[0]:
            if re.search(r'owner|consult|contract|company|person|applicant|geom|polygon|wkt|coordinates', c, re.I):
                err(f'{f}: column {c} is not allowed')
        for r in rows:
            for c, v in r.items():
                if v and NAME_MARKS.search(v) and v.upper() not in ALLOWED_PLACE_WORDS:
                    err(f'{f}: {c}={v!r} looks like a company or person name')
    for r in t['communities.csv']:
        for c in ('centroid_lon', 'centroid_lat'):
            if r[c] and len(r[c].split('.')[-1]) > 4:
                err('communities: centroid has more than 4 decimals')

    # 4. crosswalk joins
    # A few DLD areas carry a DM number that has no community in the DM layer or in the population table
    # (301, 451, 500, 600, 888, 900). They stay in the crosswalk with empty community names; see METHOD.md.
    comm = {r['community_no'] for r in t['communities.csv']}
    extra = sorted({r['community_no'] for r in t['crosswalk_community_area.csv'] if r['community_no'] not in comm}, key=int)
    print('note: crosswalk numbers outside the DM community layer:', ', '.join(extra) or 'none')
    if len(extra) > 10:
        err('crosswalk: too many DM numbers outside the community layer')
    for r in t['crosswalk_community_area.csv']:
        if r['community_no'] in comm and not r['community_name_en']:
            err(f"crosswalk: community {r['community_no']} has no name")

    # 5. optional: rebuild from the sources and compare byte for byte
    if a.permits and a.kml:
        tmp = tempfile.mkdtemp()
        shutil.copytree(os.path.join(ROOT, 'tools'), os.path.join(tmp, 'tools'))
        cmd = [sys.executable, os.path.join(tmp, 'tools', 'build.py'), '--permits', a.permits, '--kml', a.kml]
        if a.dsc: cmd += ['--dsc', a.dsc]
        if a.names: cmd += ['--names', a.names]
        subprocess.run(cmd, check=True)
        for f in FILES:
            if open(os.path.join(tmp, 'data', f), 'rb').read() != open(os.path.join(DATA, f), 'rb').read():
                err(f'rebuild: {f} differs from the committed table')
        shutil.rmtree(tmp)
        print('rebuild compared')

    print('OK' if not errors else f'{len(errors)} problem(s)')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
