#!/usr/bin/env python3
"""Draw the README charts from data/. Standard library for the SVG; Google Chrome (headless) turns them into pictures;
Pillow makes the WebP files and draws the animated dot map.

    python tools/charts.py            # writes img/slope.webp, img/permits.webp, img/growth.webp
"""
import csv, math, os, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, IMG = os.path.join(ROOT, 'data'), os.path.join(ROOT, 'img')
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
NAVY0, NAVY1 = '#102a52', '#094a68'
MINT, CREAM, ORANGE, MUTED = '#7fd6c2', '#fbf6ea', '#f47a3c', '#cfe8ee'
FONT = "'Helvetica Neue',Helvetica,Arial,sans-serif"
MIN_BASE = 5000          # slope chart: communities with at least this many residents in 2018
TOP = 15


def rows(name):
    return list(csv.DictReader(open(os.path.join(DATA, name), encoding='utf-8')))


def title_case(s):
    small = {'AL', 'BIN'}
    out = []
    for w in s.split():
        out.append(w.capitalize() if w not in small else w.capitalize())
    return ' '.join(out).replace('Ind.', 'Industrial')


def page(svg, W, H):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}'
            f'html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{NAVY0}}}</style></head>'
            f'<body>{svg}</body></html>')


def render(svg, W, H, out, scale=2):
    tmp = tempfile.mkdtemp()
    hp = os.path.join(tmp, 'c.html')
    open(hp, 'w', encoding='utf-8').write(page(svg, W, H))
    if os.path.exists(out):
        os.remove(out)
    # Chrome may exit non-zero on teardown after the shot is written, so check the file instead of the exit code
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--force-device-scale-factor={scale}',
                    f'--user-data-dir={tmp}/profile', f'--window-size={W},{H}', f'--screenshot={out}', 'file://' + hp],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if not os.path.exists(out):
        raise SystemExit('Chrome wrote no ' + out)
    from PIL import Image
    webp = out[:-4] + '.webp'                       # README pictures are WebP, 1,100 px wide
    im = Image.open(out).convert('RGB')
    im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS).save(webp, 'WEBP', quality=72, method=6)
    os.remove(out)
    print('wrote', webp)


def frame(W, H, kicker, title, sub, foot):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY0}"/>'
            f'<stop offset="1" stop-color="{NAVY1}"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
            f'<text x="56" y="62" fill="{MINT}" font-size="17" font-weight="700" letter-spacing=".04em">{kicker}</text>'
            f'<text x="56" y="104" fill="#fff" font-size="36" font-weight="700">{title}</text>'
            f'<text x="56" y="138" fill="{MUTED}" font-size="{18 if len(sub) < 125 else 15.5}">{sub}</text>'
            f'<text x="56" y="{H - 30}" fill="{MINT}" font-size="17" font-weight="700">taza.ae'
            f'<tspan fill="{MUTED}" font-weight="400" font-size="14" dx="14">{foot}</tspan></text>')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;')


# ---------------------------------------------------------------- slope chart
def slope():
    pop = [r for r in rows('population_by_community.csv') if r['pop_2018'] and r['pop_2025'] and int(r['pop_2018']) >= MIN_BASE]
    pop.sort(key=lambda r: -float(r['change_pct_2018_2025']))
    top = pop[:TOP]
    tot = {int(r['year']): int(r['population']) for r in rows('population_totals.csv')}
    city = 100 * (tot[2025] - tot[2018]) / tot[2018]
    W, H = 1280, 1060
    x0, x1 = 330, 640
    yt, yb = 215, H - 110
    lo, hi = math.log(5000), math.log(70000)
    Y = lambda v: yb - (math.log(v) - lo) / (hi - lo) * (yb - yt)
    s = frame(W, H, 'TAZA  ·  DUBAI GROWTH', f'The {TOP} fastest-growing communities in Dubai',
              f'Residents 2018 → 2025, communities with {MIN_BASE:,} or more residents in 2018. '
              f'Dubai as a whole: +{city:.0f}%.', 'Source: Dubai Statistics Center, Estimated Population by Community · github.com/taza-ae/dubai-growth')
    for v in (5000, 10000, 20000, 40000, 70000):
        y = Y(v)
        s += f'<line x1="{x0 - 30}" x2="{x1 + 30}" y1="{y:.1f}" y2="{y:.1f}" stroke="#fff" stroke-opacity=".10"/>'
        s += f'<text x="{x0 - 42}" y="{y + 5:.1f}" fill="{MUTED}" fill-opacity=".7" font-size="14" text-anchor="end">{v // 1000}k</text>'
    s += f'<text x="{x0}" y="{yt - 30}" fill="{MUTED}" font-size="17" font-weight="700" text-anchor="middle">2018</text>'
    s += f'<text x="{x1}" y="{yt - 30}" fill="{MUTED}" font-size="17" font-weight="700" text-anchor="middle">2025</text>'
    # right labels: spread so they do not overlap
    items = sorted(top, key=lambda r: -int(r['pop_2025']))
    ys = [Y(int(r['pop_2025'])) for r in items]
    gap = 46
    for _ in range(200):
        for i in range(1, len(ys)):
            if ys[i] - ys[i - 1] < gap:
                d = (gap - (ys[i] - ys[i - 1])) / 2
                ys[i - 1] -= d; ys[i] += d
        ys = [min(max(y, yt + 6), yb + 20) for y in ys]
    for r, ly in zip(items, ys):
        a, b = int(r['pop_2018']), int(r['pop_2025'])
        rank = top.index(r) + 1
        col = ORANGE if rank <= 3 else MINT
        s += (f'<line x1="{x0}" y1="{Y(a):.1f}" x2="{x1}" y2="{Y(b):.1f}" stroke="{col}" stroke-width="{3 if rank <= 3 else 2}" '
              f'stroke-opacity="{1 if rank <= 3 else .75}"/>')
        s += f'<circle cx="{x0}" cy="{Y(a):.1f}" r="5" fill="{col}"/><circle cx="{x1}" cy="{Y(b):.1f}" r="6" fill="{col}"/>'
        s += f'<path d="M{x1 + 10},{Y(b):.1f} L{x1 + 40},{ly:.1f} L{x1 + 50},{ly:.1f}" fill="none" stroke="#fff" stroke-opacity=".25"/>'
        known = r['known_as'].split('; ')[0] if r['known_as'] else ''
        known = known.title() if known.isupper() else known
        name = esc(title_case(r['name_en']))
        s += (f'<text x="{x1 + 58}" y="{ly + 2:.1f}" fill="#fff" font-size="18" font-weight="700">{name}'
              f'<tspan fill="{col}" dx="10">+{float(r["change_pct_2018_2025"]):.0f}%</tspan></text>')
        s += (f'<text x="{x1 + 58}" y="{ly + 22:.1f}" fill="{MUTED}" font-size="14">'
              f'{a:,} → {b:,}' + (f'  ·  {esc(known)}' if known else '') + '</text>')
    s += '</svg>'
    render(s, W, H, os.path.join(IMG, 'slope.png'))


# ---------------------------------------------------------------- permits per year
def permits():
    yr = rows('permits_by_year.csv')
    W, H = 1280, 700
    l, r_, t, b = 110, 1200, 215, H - 110
    mx = max(int(y['new_building_permits']) for y in yr)
    top = math.ceil(mx / 1000) * 1000
    Y = lambda v: b - v / top * (b - t)
    bw = (r_ - l) / len(yr)
    s = frame(W, H, 'TAZA  ·  DUBAI GROWTH', 'New-building permits issued in Dubai, by year',
              'Permits issued by Dubai Municipality. Areas permitted by other authorities (Dubai Development Authority, Trakhees and others) are not included. *2026 to 26 October.',
              'Source: Dubai Municipality, Building Permits · github.com/taza-ae/dubai-growth')
    for v in range(0, top + 1, 1000):
        s += f'<line x1="{l}" x2="{r_}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#fff" stroke-opacity=".10"/>'
        s += f'<text x="{l - 14}" y="{Y(v) + 5:.1f}" fill="{MUTED}" fill-opacity=".7" font-size="14" text-anchor="end">{v:,}</text>'
    parts = [('new_villa_permits', MINT, 'Villas'), ('new_multistorey_permits', ORANGE, 'Multi-storey'),
             ('new_other_permits', CREAM, 'Other new buildings')]
    for i, y in enumerate(yr):
        x = l + i * bw + bw * .18
        w = bw * .64
        base = 0
        part = y['year'] == '2026'
        for k, col, _ in parts:
            v = int(y[k])
            s += (f'<rect x="{x:.1f}" y="{Y(base + v):.1f}" width="{w:.1f}" height="{Y(base) - Y(base + v):.1f}" '
                  f'fill="{col}" fill-opacity="{.8 if part else 1}" rx="2"/>')
            base += v
        s += f'<text x="{x + w / 2:.1f}" y="{Y(base) - 12:.1f}" fill="#fff" font-size="17" font-weight="700" text-anchor="middle">{base:,}</text>'
        s += (f'<text x="{x + w / 2:.1f}" y="{b + 28}" fill="{MUTED}" font-size="16" text-anchor="middle">'
              f'{y["year"]}{"*" if part else ""}</text>')
    lx = l
    for k, col, name in parts:
        s += f'<rect x="{lx}" y="165" width="14" height="14" rx="2" fill="{col}"/><text x="{lx + 22}" y="177" fill="{MUTED}" font-size="15">{name}</text>'
        lx += 40 + len(name) * 8
    s += '</svg>'
    render(s, W, H, os.path.join(IMG, 'permits.png'))


# ---------------------------------------------------------------- dot map, year by year
def dotmap():
    from PIL import Image, ImageDraw, ImageFont
    pop = rows('population_by_community.csv')
    cen = {r['community_no']: (float(r['centroid_lon']), float(r['centroid_lat']))
           for r in rows('communities.csv') if r['centroid_lon']}
    tot = {int(r['year']): int(r['population']) for r in rows('population_totals.csv')}
    years = sorted(tot)
    # Hatta, an exclave 100 km inland, is left off the picture (it stays in the tables)
    pts = [(cen[r['community_no']], r) for r in pop if r['community_no'] in cen and cen[r['community_no']][0] < 55.62]
    # Turn the city so the coast runs left to right, sea on top: Jebel Ali on the left, Deira on the right.
    c = math.cos(math.radians(25.1))
    ang = math.atan2(25.27 - 24.99, (55.33 - 55.03) * c)
    def rot(lon, lat):
        x, y = (lon - 55.2) * c, lat - 25.1
        return x * math.cos(-ang) - y * math.sin(-ang), x * math.sin(-ang) + y * math.cos(-ang)
    # frame the communities where people live (3,000+ residents in 2025); the empty desert ones may fall outside
    xy = [rot(*p[0]) for p in pts if int(p[1]['pop_2025'] or 0) >= 3000]
    xs, ys = [q[0] for q in xy], [q[1] for q in xy]
    W, H, S = 1280, 720, 2
    mx0, mx1, my0, my1 = 90, 1190, 200, 600
    k = min((mx1 - mx0) / (max(xs) - min(xs)), (my1 - my0) / (max(ys) - min(ys)))
    ox = mx0 + ((mx1 - mx0) - (max(xs) - min(xs)) * k) / 2
    oy = my0 + ((my1 - my0) - (max(ys) - min(ys)) * k) / 2
    def P(lon, lat):
        x, y = rot(lon, lat)
        return ox + (x - min(xs)) * k, oy + (max(ys) - y) * k
    LABELS = {'392': 'Dubai Marina', '681': 'JVC', '345': 'Downtown', '624': 'International City', '125': 'Deira', '599': 'Jebel Ali'}
    font = '/System/Library/Fonts/HelveticaNeue.ttc'
    F = lambda sz, i=0: ImageFont.truetype(font, sz * S, index=i)
    bg = Image.new('RGB', (W * S, H * S))
    d = ImageDraw.Draw(bg)
    c0, c1 = (16, 42, 82), (9, 74, 104)
    for y in range(H * S):
        tt = y / (H * S)
        d.line([0, y, W * S, y], fill=tuple(round(a + (b - a) * tt) for a, b in zip(c0, c1)))
    R = lambda v: math.sqrt(max(v, 0)) * .07
    frames = []
    seq = years + [years[-1]] * 3
    for n, y in enumerate(seq):
        im = bg.copy()
        d = ImageDraw.Draw(im, 'RGBA')
        d.text((56 * S, 44 * S), 'TAZA  ·  DUBAI GROWTH', font=F(17, 1), fill=MINT)
        d.text((56 * S, 72 * S), 'Where Dubai’s residents live', font=F(34, 1), fill='#ffffff')
        d.text((56 * S, 645 * S), 'taza.ae', font=F(17, 1), fill=MINT)
        d.text((128 * S, 647 * S), 'Source: Dubai Statistics Center, Estimated Population by Community · '
               'one dot per community at its centre, Hatta not shown · github.com/taza-ae/dubai-growth', font=F(13), fill=MUTED)
        for (lon, lat), r in sorted(pts, key=lambda p: -int(p[1][f'pop_{y}'] or 0)):
            v = int(r[f'pop_{y}'] or 0)
            if not v:
                continue
            x, yy = P(lon, lat); rad = max(R(v), 1.2)
            if not (40 < x < 1240 and 165 < yy < 625):
                continue
            grow = int(r['pop_2018'] or 0)
            hot = y > 2018 and grow >= MIN_BASE and v / grow >= 1.5
            col = (244, 122, 60, 215) if hot else (127, 214, 194, 190)
            d.ellipse([(x - rad) * S, (yy - rad) * S, (x + rad) * S, (yy + rad) * S], fill=col,
                      outline=(16, 42, 82, 160), width=S)
        for no, lab in LABELS.items():
            if no in cen:
                x, yy = P(*cen[no])
                d.text(((x) * S, (yy + 4) * S), lab, font=F(14, 1), fill=(255, 255, 255, 230), anchor='mt',
                       stroke_width=3, stroke_fill=(16, 42, 82, 200))
        d.text((640 * S, 150 * S), 'A R A B I A N   G U L F', font=F(15, 1), fill=(127, 214, 194, 150), anchor='mm')
        d.text((1220 * S, 40 * S), str(y), font=F(64, 1), fill='#ffffff', anchor='ra')
        d.text((1220 * S, 116 * S), f'{tot[y] / 1e6:.2f} million residents', font=F(18, 1), fill=MUTED, anchor='ra')
        d.ellipse([960 * S, 148 * S, 972 * S, 160 * S], fill=(244, 122, 60, 215))
        d.text((980 * S, 146 * S), '1.5× its 2018 size or more', font=F(14), fill=MUTED)
        d.ellipse([960 * S, 170 * S, 972 * S, 182 * S], fill=(127, 214, 194, 190))
        d.text((980 * S, 168 * S), 'other communities', font=F(14), fill=MUTED)
        frames.append(im.resize((W, H), Image.LANCZOS))
    dur = [900] * len(years) + [900] * 3
    dur[0] = 1400
    small = [f.convert('RGB').resize((800, 450), Image.LANCZOS) for f in frames]
    small[0].save(os.path.join(IMG, 'growth.webp'), 'WEBP', save_all=True, append_images=small[1:], duration=dur,
                  loop=0, quality=62, method=6)
    print('wrote img/growth.webp')


if __name__ == '__main__':
    os.makedirs(IMG, exist_ok=True)
    slope(); permits(); dotmap()
