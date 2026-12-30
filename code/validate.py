"""Independent IPL reconciliation via flattened delivery records and Decimal ratios."""
import csv,sys,json,zipfile,itertools,collections
from decimal import Decimal
from pathlib import Path
base=Path(sys.argv[1]); result=Path(sys.argv[2])
rows=list(csv.DictReader(open(result/'innings.csv')))
benchmark=list(csv.DictReader(open(result/'benchmark-cells.csv')))
# independently use scorecard name and enumerate batting-order appearances from flattened deliveries
seasons={2013:(206,178,8),2014:(339,273,13),2015:(204,163,10),2016:(291,259,11),2017:(386,273,14),2018:(441,320,14),2019:(342,230,10),2020:(375,236,13),2021:(484,354,12),2022:(458,312,16),2023:(362,236,12),2024:(531,346,11),2025:(285,203,8),2026:(477,288,11)}
tot=collections.defaultdict(collections.Counter); lookup=collections.defaultdict(collections.Counter); personal=collections.defaultdict(collections.Counter)
roster=collections.Counter(); venue_lookup=collections.defaultdict(collections.Counter); phase_lookup=collections.defaultdict(collections.Counter); opening=collections.defaultdict(collections.Counter)
with zipfile.ZipFile(base/'ipl_json.zip') as z:
 for f in z.namelist():
  if not f.endswith('.json'):continue
  m=json.loads(z.read(f)); year=int(m['info']['dates'][0][:4])
  if 'SV Samson' in itertools.chain.from_iterable(m['info']['players'].values()):roster[year]+=1
  for i in m['innings']:
   if i.get('super_over'):continue
   flat=[(o['over'],d) for o in i['overs'] for d in o['deliveries']]
   order=list(dict.fromkeys(n for _,d in flat for n in (d['batter'],d['non_striker'])))
   ss=[d for _,d in flat if d['batter']=='SV Samson' and 'wides' not in d.get('extras',{})]
   if 'SV Samson' in order:
    observed=(sum(d['runs']['batter'] for d in ss),len(ss),sum(w['player_out']=='SV Samson' and w['kind'] not in ('retired hurt','retired not out') for _,d in flat for w in d.get('wickets',[])))
    tot[year].update(dict(zip(('runs','balls','out'),observed)))
    a=[r for r in rows if r['format']=='IPL' and r['match']==f[:-5]]
    assert len(a)==1
    assert tuple(int(a[0][field]) for field in ['runs','balls','dismissals'])==observed
    assert int(a[0]['slot'])==order.index('SV Samson')+1
    assert int(a[0]['first10_runs'])==sum(d['runs']['batter'] for d in ss[:10])
    assert int(a[0]['first10_balls'])==len(ss[:10])
    winner=m['info']['outcome'].get('winner')
    assert a[0]['result']==('Win' if winner==i['team'] else 'Loss' if winner else 'No decision')
    assert int(a[0]['potm'])==int('SV Samson' in m['info'].get('player_of_match',[]))
   for over,d in flat:
    if 'wides' in d.get('extras',{}):continue
    pos=order.index(d['batter'])+1
    k=(year,'1–6' if over<6 else '7–15' if over<15 else '16–20','1–2' if pos<=2 else '3–5' if pos<=5 else '6+')
    store=(personal if d['batter']=='SV Samson' else lookup)[k]
    store.update({'runs':d['runs']['batter'],'balls':1})
    if d['batter']!='SV Samson':
      venue_lookup[k+(m['info'].get('venue','Unknown'),)].update({'runs':d['runs']['batter'],'balls':1})
      phase_lookup[k[:2]].update({'runs':d['runs']['batter'],'balls':1})
   if year==2026:
    for batter in order[:2]:
     balls=[d for _,d in flat if d['batter']==batter and 'wides' not in d.get('extras',{})]
     opening[batter].update({'runs':sum(d['runs']['batter'] for d in balls),'balls':len(balls),'first10_runs':sum(d['runs']['batter'] for d in balls[:10]),'first10_balls':len(balls[:10])})
for year,expected in seasons.items():
 assert tuple(tot[year][c] for c in ('runs','balls','out'))==expected,(year,tot[year],expected)
print('PASS 14 individual seasons and every IPL innings independently matched, including role and first ten balls.')
for k,v in personal.items():
 yr,phase,role=k
 a=[r for r in benchmark if int(r['year'])==yr and r['phase']==phase and r['slot_group']==role]
 assert sum(int(r['runs']) for r in a)==v['runs']
 assert sum(int(r['balls']) for r in a)==v['balls']
 assert all(int(r['peer_runs'])==lookup[k]['runs'] and int(r['peer_balls'])==lookup[k]['balls'] for r in a)
 independent=Decimal(v['balls'])*Decimal(lookup[k]['runs'])/Decimal(lookup[k]['balls'])
 assert abs(independent-sum(Decimal(r['expected_runs']) for r in a))<Decimal('0.00000001')
for row in benchmark:
 k=(int(row['year']),row['phase'],row['slot_group'])
 vr=venue_lookup[k+(row['venue'],)]
 ar=phase_lookup[k[:2]]
 assert int(row['venue_peer_balls'])==vr['balls']
 b=Decimal(row['balls'])
 if vr['balls']>=100: assert abs(b*Decimal(vr['runs'])/Decimal(vr['balls'])-Decimal(row['venue_expected_runs']))<Decimal('0.00000001')
 else: assert not row['venue_expected_runs']
 assert abs(b*Decimal(ar['runs'])/Decimal(ar['balls'])-Decimal(row['phase_only_expected_runs']))<Decimal('0.00000001')
peer_rows=list(csv.DictReader(open(result/'opening-peers-2026.csv')))
assert {x['player'] for x in peer_rows}=={name for name,val in opening.items() if val['balls']>=150}
for row in peer_rows: assert all(int(row[c])==opening[row['player']][c] for c in ('runs','balls','first10_runs','first10_balls'))
print('PASS all IPL benchmark cells independently checked:',len(personal),'including venue and phase-only ablations, team winner/POTM and opening peers.')
print('Archive roster',dict(sorted(roster.items())),sum(roster.values()),'official191; use official appearances, covered batting totals reconciled.')
