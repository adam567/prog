"""Turn the 2026 MyFitnessPal diary + custom foods (TSV, not in git) into
PH3 'foods' and 'diet' documents. Usage: python mfp_import.py > out.json"""
import csv, json, re, sys, hashlib
from collections import defaultdict

G = {'g': 1, 'g.': 1, 'gram': 1, 'grams': 1, 'gram(s)': 1, 'milliliter': 1,
     'oz': 28.35, 'oz.': 28.35, 'ounce': 28.35, 'lb': 453.6}
ALIAS = {
    'Fage - Fage Total 0%': 'Fage Total 0% Greek Yogurt',
    'Fage - Total 0% Greek Yogurt': 'Fage Total 0% Greek Yogurt',
    'Kirkland - Egg Whites': 'Kirkland Liquid Egg Whites',
    'Kirkland Signature Egg Whites - Liquid Egg Whites': 'Kirkland Liquid Egg Whites',
    'Eggs, large': 'Egg, large', 'Egg': 'Egg, large',
    'flank steak - Flank Steak': 'Flank Steak',
    'Grilled chicken breast - Grilled chicken breast': 'Grilled chicken breast',
    '92% beef - 92% beef': 'Ground beef 92%',
    'Homemade - Chicken Breast - Brined - Boneless - Skinless - No Oil': 'Chicken Breast - Brined - Boneless - Skinless - No Oil',
    'Usda - Pork Shoulder Cooked': 'Pork Shoulder, cooked (USDA)',
    'Pork Shoulder': 'Pork Shoulder, cooked (USDA)',
}
UNIT_G = {'Egg, large': ('egg', 50)}  # count foods that also have a known weight
FLAGS = {
    ('2026-12-15', 'Chicken Soup - Chicken Tenderloin'): '31,000 g? Probably a typo.',
    ('2026-10-22', 'Peanut Butter'): '1.8 cups (2,756 kcal)? Check this.',
    ('2026-11-25', 'Braised - Chuck Roast'): 'Logged with no macros.',
    ('2026-11-20', 'Homemade - Meatball'): '450 kcal and 0 g protein? Check this.',
    ('2026-12-15', 'Pork Shoulder, cooked (USDA)'): 'Same 364 g logged twice (Homemade and USDA)?',
}

def fid(name):
    return 'f' + hashlib.md5(name.lower().encode()).hexdigest()[:8]

def num(s):
    s = s.replace(',', '')
    if '/' in s:
        a, b = s.split('/'); return float(a) / float(b)
    return float(s)

foods = {}
for name, brand, per, kcal, f, c, p in csv.reader(open('mfp_custom.tsv', encoding='utf-8'), delimiter='\t'):
    f_ = {'id': fid(name), 'name': name, 'brand': brand, 'custom': True}
    if per == 'link':
        f_.update(basis='u', unit='link')
    else:
        k = 100 / float(per); f_.update(basis='g')
        kcal, f, c, p = float(kcal) * k, float(f) * k, float(c) * k, float(p) * k
    f_.update(kcal=round(float(kcal), 1), p=round(float(p), 2), c=round(float(c), 2), f=round(float(f), 2))
    foods[name] = f_

acc = defaultdict(lambda: [0, 0, 0, 0, 0])  # name -> kcal,p,c,f,amount
basis = {}
days = defaultdict(list)
for date, meal, raw, kcal, c, f, p in csv.reader(open('mfp_2026.tsv', encoding='utf-8'), delimiter='\t'):
    m = re.match(r'^(.*), ((?:\d+/\d+|\d[\d.,]*) ?(.*))$', raw)
    name, amt, unit = m.group(1), m.group(2), m.group(3).strip()
    qty = num(re.match(r'[\d.,]+(?:/\d+)?', amt).group(0))
    unit = re.sub(r'^/\d+ ?', '', unit)
    name = ALIAS.get(name, name)
    if ' - ' in name and name.split(' - ', 1)[1] in foods: name = name.split(' - ', 1)[1]
    kcal, c, f, p = float(kcal), float(c), float(f), float(p)
    if unit.lower() in G:
        b, q, u = 'g', qty * G[unit.lower()], ''
    elif name in UNIT_G:
        u, w = UNIT_G[name]; b, q = 'g', qty * w
    else:
        b, q, u = 'u', qty, re.sub(r'^(egg|tortilla|bar|link|piece|ball|cookie)s?\b.*', r'\1', unit)
    basis.setdefault(name, (b, u))
    if basis[name][0] == b:
        a = acc[name]; a[0] += kcal; a[1] += p; a[2] += c; a[3] += f; a[4] += q
    e = {'meal': meal, 'food': fid(name), 'name': name, 'qty': round(q, 1), 'basis': b,
         'kcal': round(kcal), 'p': round(p, 1), 'c': round(c, 1), 'f': round(f, 1)}
    if u and b == 'u': e['unit'] = u
    fl = FLAGS.get((date, name))
    if fl: e['flag'] = fl
    days[date].append(e)

for name, (k, p, c, f, q) in acc.items():
    if name in foods or not q: continue
    b, u = basis[name]; s = 100 / q if b == 'g' else 1 / q
    fo = {'id': fid(name), 'name': name, 'brand': name.split(' - ')[0] if ' - ' in name else '', 'custom': False,
          'basis': b, 'kcal': round(k * s, 1), 'p': round(p * s, 2), 'c': round(c * s, 2), 'f': round(f * s, 2)}
    if b == 'u': fo['unit'] = u
    if name in UNIT_G: fo['unit'], fo['unitG'] = UNIT_G[name]
    foods[name] = fo

out_days = {}
for d, es in days.items():
    for i, e in enumerate(es): e['id'] = f'm{d.replace("-", "")}{i:02d}'
    out_days[d] = {'entries': es, 'src': 'mfp', 'cal': round(sum(e['kcal'] for e in es)),
                   'p': round(sum(e['p'] for e in es)), 'c': round(sum(e['c'] for e in es)), 'f': round(sum(e['f'] for e in es))}
json.dump({'foods': list(foods.values()), 'days': out_days}, sys.stdout, indent=1)
