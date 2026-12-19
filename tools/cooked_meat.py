"""Adam weighs meat cooked, so every meat in the food library uses cooked
numbers (his "use cooked meat everywhere", 2026-12-19). Raw entries are
folded into their cooked version (uses add up, meals and diary entries
repoint) or converted in place (id kept, so references stay valid).

Usage: python cooked_meat.py live.json > out.json   (live.json = GET /api/data)
Writes {"foods": [...], "meals": [...], "diet": {...}} ready to PUT.
"""
import json, sys

# raw name -> cooked name it folds into
FOLD = {
    'Chicken tenderloin, raw (Tyson)': 'Chicken breast, cooked (no oil)',
    'Ground chicken, raw': 'Ground chicken, cooked',
    'Ground turkey 93% lean, raw': 'Ground turkey 93% lean, cooked',
    'Flank steak, raw': 'Flank steak, cooked',
    'Pork Loin (Not Tenderloin) - Uncooked': 'Pork loin, roasted',
}
# name -> new fields (cooked values; per 100 g). id stays the same.
CONVERT = {
    'Chicken breast, cooked (no oil)': dict(name='Chicken breast or tenderloin, cooked (no oil)'),
    'Ground chicken breast, raw': dict(name='Ground chicken breast, cooked', kcal=160, p=30.6, c=0, f=3.5, src='USDA'),
    'Lean ground beef 90-95%, raw': dict(name='Lean ground beef 90-95%, cooked', kcal=210, p=28.5, c=0, f=10, src='USDA'),
    'Ground beef 80/20, raw': dict(name='Ground beef 80/20, cooked', kcal=272, p=27.4, c=0, f=17.4, src='USDA'),
    'Ground turkey 99% lean, raw': dict(name='Ground turkey 99% lean, cooked', kcal=140, p=32, c=0, f=1.7, src='label'),
    'Prime steak (ribeye, NY strip), raw': dict(name='Ribeye or NY strip, cooked', kcal=390, p=22, c=0, f=33, src='USDA'),
    'Eye of round, raw': dict(name='Eye of round, cooked', kcal=190, p=29, c=0, f=7.5, src='USDA'),
    'Niman Ranch Sweet Italian Sausage': dict(name='Italian sausage, cooked (Niman Ranch)', kcal=344, p=19.1, c=4.3, f=27.3, src='USDA'),
    'No Name - Bistro Steak, Beef Sirloin Filet': dict(name='Sirloin steak, cooked', kcal=180, p=24.7, c=0, f=8.5, src='USDA'),
}

live = json.load(open(sys.argv[1], encoding='utf-8'))
foods = live['foods']['value']
meals = (live.get('meals') or {}).get('value') or []
diet = live['diet']['value']
by = {f['name']: f for f in foods}
remap = {}
for raw, cooked in FOLD.items():
    if raw not in by: continue
    r, c = by[raw], by[cooked]
    c['uses'] = (c.get('uses') or 0) + (r.get('uses') or 0)
    remap[r['id']] = c
    foods.remove(r)
for name, upd in CONVERT.items():
    if name in by: by[name].update(upd)
for m in meals:
    for it in m['items']:
        if it['food'] in remap: it['food'] = remap[it['food']]['id']
for d in diet['days'].values():
    for e in d.get('entries') or []:
        if e['food'] in remap: e['food'] = remap[e['food']]['id']  # entries keep their logged numbers
json.dump({'foods': foods, 'meals': meals, 'diet': diet}, sys.stdout, indent=1)
