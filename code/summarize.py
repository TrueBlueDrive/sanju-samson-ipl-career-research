"""Derive article summaries and conditional innings-cluster bootstrap intervals."""
import csv,random,statistics,json,sys,collections
from pathlib import Path
base=Path(sys.argv[1])
rows=list(csv.DictReader(open(base/'innings.csv'))); cells=list(csv.DictReader(open(base/'benchmark-cells.csv')))
def number(v):return round(v,8)
def summarize(a):
 r,b,d=[sum(int(x[c]) for x in a) for c in ('runs','balls','dismissals')]
 fr,fb=[sum(int(x[c]) for x in a) for c in ('first10_runs','first10_balls')]
 v=dict(innings=len(a),runs=r,balls=b,outs=d,first10_runs=fr,first10_balls=fb,under10=sum(int(x['runs'])<10 for x in a),reached10balls=sum(int(x['balls'])>=10 for x in a),notouts=len(a)-d,median_runs=statistics.median(int(x['runs']) for x in a) if a else None)
 return v
def combine(a):
 r=sum(int(x['runs']) for x in a);b=sum(int(x['balls']) for x in a)
 return dict(runs=r,balls=b,expected=number(sum(float(x['expected_runs']) for x in a)),phase_only_expected=number(sum(float(x['phase_only_expected_runs']) for x in a)),venue_matched_balls=sum(int(x['balls']) for x in a if x['venue_expected_runs']),venue_matched_runs=sum(int(x['runs']) for x in a if x['venue_expected_runs']),venue_expected=number(sum(float(x['venue_expected_runs']) for x in a if x['venue_expected_runs'])))
def match(a):return [c for c in cells if c['match'] in {x['match'] for x in a}]
def bootstrap(a):
 grouped=[]
 for r in a:
  s=combine(match([r]));grouped.append((s['runs']-s['expected'],s['balls']))
 rng=random.Random(20261230); gaps=[]
 for i in range(5000):
  sample=rng.choices(grouped,k=len(grouped));gap=sum(t[0] for t in sample);b=sum(t[1] for t in sample)
  if b:gaps.append(100*gap/b)
 gaps.sort();return [number(gaps[int(.025*(len(gaps)-1))]),number(gaps[int(.975*(len(gaps)-1))])]
ipl=[r for r in rows if r['format']=='IPL']
roles=['Opener','Middle (3–5)','Lower (6+)']
season=[]
for yr in range(2013,2027):
 a=[r for r in ipl if r['season']==str(yr)];c=match(a); d=summarize(a);d.update(combine(c));d.update(season=yr,roles=[len([r for r in a if r['role']==role]) for role in roles],phases=[dict(phase=phase,**combine([r for r in c if r['phase']==phase])) for phase in ['1–6','7–15','16–20']])
 d['ci']=bootstrap(a)
 d['results']=[{'result':label,**{**summarize(b),**combine(match(b))},'potm':sum(int(r['potm']) for r in b)} for label in ['Win','Loss','No decision'] if (b:=[r for r in a if r['result']==label])]
 d['potm']=sum(int(r['potm']) for r in a)
 d['positive_wins']=sum(r['result']=='Win' and combine(match([r]))['runs']-combine(match([r]))['expected']>=15 for r in a)
 d['win_thresholds']={str(t):sum(r['result']=='Win' and combine(match([r]))['runs']-combine(match([r]))['expected']>=t for r in a) for t in (10,15,20)}
 season.append(d)
a=[r for r in ipl if r['season']=='2026']
stress=[]
for title,b in [('All 14 innings',a),('Without two hundreds',[r for r in a if int(r['runs'])<100]),('Without all three not-outs',[r for r in a if int(r['dismissals'])])]:
 stress.append(dict(title=title,**{**summarize(b),**combine(match(b))}))
role=[]
for name in roles:
 b=[r for r in ipl if r['role']==name];role.append(dict(role=name,**{**summarize(b),**combine(match(b))},ci=bootstrap(b)))
world=[r for r in rows if r['format']=='T20I' and r['season']=='2026' and 'World Cup' in r['event']]
peers=sorted(list(csv.DictReader(open(base/'opening-peers-2026.csv'))),key=lambda r:float(r['runs'])/float(r['balls']),reverse=True)
innings2026=[]
for r in a:
 c=combine(match([r]));innings2026.append(dict(**r,expected=c['expected'],surplus=number(c['runs']-c['expected'])))
output=dict(seasons=season,stress=stress,roles=role,innings2026=innings2026,peers=peers,wc=summarize(world),t20i_covered=summarize([r for r in rows if r['format']=='T20I']),coverage=json.load(open(base/'coverage.json')))
(base/'summary.json').write_text(json.dumps(output,indent=2)+'\n')
