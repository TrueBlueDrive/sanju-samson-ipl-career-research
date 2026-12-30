"""Ball-by-ball analysis: Samson stable registry ID, credited balls incl no-balls."""
from collections import defaultdict
from pathlib import Path
import csv, json, sys, zipfile
PLAYER='a4cc73aa'
FILES={'IPL':'ipl_json.zip','T20I':'t20s_male_json.zip','ODI':'odis_male_json.zip'}
base=Path(sys.argv[1]); dest=Path(sys.argv[2]); dest.mkdir(exist_ok=True)
peer=defaultdict(lambda:[0,0])
target=defaultdict(lambda:[0,0]); peer_venue=defaultdict(lambda:[0,0]); peer_phase=defaultdict(lambda:[0,0])
innings=[]; matches={}; cells=[]; peers=defaultdict(lambda:[0,0])
for fmt,fn in FILES.items():
    dates=[]; played=[]
    with zipfile.ZipFile(base/fn) as z:
        for name in z.namelist():
            if not name.endswith('.json'): continue
            m=json.loads(z.read(name)); info=m['info']; date=info['dates'][0]; year=int(date[:4]); dates.append(date)
            registry=info['registry']['people']; player_names=[k for k,v in registry.items() if v==PLAYER]
            if any(p in players for p in player_names for players in info.get('players',{}).values()): played.append(date)
            for inn in m['innings']:
                if inn.get('super_over') or (fmt!='IPL' and inn['team']!='India'):continue
                order=[]; faced=defaultdict(int); runs=balls=outs=early_r=early_b=early_zero=zeros=fours=sixes=0; legal=0; no_ball=0
                per=defaultdict(lambda:[0,0])
                tournament=info.get('event',{}).get('name',''); venue=info.get('venue','Unknown')
                opposing=next((t for t in info['teams'] if t!=inn['team']),'')
                winner=info.get('outcome',{}).get('winner')
                result='Win' if winner==inn['team'] else 'Loss' if winner else 'No decision'
                potm=any(registry.get(nm)==PLAYER for nm in info.get('player_of_match',[]))
                for over in inn['overs']:
                    phase='1–6' if over['over']<6 else '7–15' if over['over']<15 else '16–20'
                    for d in over['deliveries']:
                        for nm in (d['batter'],d['non_striker']):
                            if nm not in order:order.append(nm)
                        batter=d['batter']; is_target=registry[batter]==PLAYER
                        slot=order.index(batter)+1; group='1–2' if slot<=2 else '3–5' if slot<=5 else '6+'
                        outs+=sum(registry[w['player_out']]==PLAYER and w['kind'] not in ('retired hurt','retired not out') for w in d.get('wickets',[]))
                        if 'wides' in d.get('extras',{}): continue
                        r=d['runs']['batter']
                        if fmt=='IPL':
                            k=(fmt,year,phase,group)
                            a=target[k] if is_target else peer[k];a[0]+=r;a[1]+=1
                            if not is_target:
                                for a in (peer_venue[k+(venue,)],peer_phase[k[:3]]):a[0]+=r;a[1]+=1
                        if fmt=='IPL' and year==2026 and group=='1–2':
                            a=peers[(registry[batter],batter)];a[0]+=r;a[1]+=1
                            if faced[batter]<10:
                                if len(a)<4:a.extend([0,0])
                                a[2]+=r;a[3]+=1
                        faced[batter]+=1
                        if not is_target:continue
                        runs+=r; balls+=1; zeros+=r==0
                        nob='noballs' in d.get('extras',{});no_ball+=nob;legal+=not nob
                        fours+=r==4 and not d['runs'].get('non_boundary',False)
                        sixes+=r==6 and not d['runs'].get('non_boundary',False)
                        if balls<=10:early_r+=r;early_b+=1;early_zero+=r==0
                        a=per[(phase,group)];a[0]+=r;a[1]+=1
                name_actual=next((nm for nm in order if registry[nm]==PLAYER),None)
                if name_actual is None:continue
                slot=order.index(name_actual)+1
                innings.append(dict(format=fmt,match=name[:-5],date=date,season=year,team=inn['team'],opponent=opposing,event=tournament,result=result,potm=int(potm),innings_no=len(innings)+1,slot=slot,role='Opener' if slot<=2 else 'Middle (3–5)' if slot<=5 else 'Lower (6+)',runs=runs,balls=balls,dismissals=outs,first10_runs=early_r,first10_balls=early_b,first10_zero=early_zero,zero_batter_runs=zeros,fours=fours,sixes=sixes,legal_balls=legal,noballs=no_ball))
                for (phase,group),(r,b) in per.items():cells.append((fmt,name[:-5],date,year,tournament,venue,phase,group,r,b))
    matches[fmt]=dict(match_files=len(dates),latest_archive=max(dates),roster_matches=len(played),last_roster=max(played))
with open(dest/'innings.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(innings[0]));w.writeheader();w.writerows(sorted(innings,key=lambda x:(x['format'],x['date'])))
with open(dest/'benchmark-cells.csv','w') as f:
 w=csv.writer(f);w.writerow(['format','match','date','year','event','venue','phase','slot_group','runs','balls','peer_runs','peer_balls','expected_runs','phase_only_expected_runs','venue_expected_runs','venue_peer_balls'])
 for fmt,mid,date,year,event,venue,phase,group,r,b in sorted(cells):
    if fmt!='IPL': continue
    pr,pb=peer[(fmt,year,phase,group)]; assert pb>0
    vr,vb=peer_venue[(fmt,year,phase,group,venue)]; ar,ab=peer_phase[(fmt,year,phase)]
    w.writerow([fmt,mid,date,year,event,venue,phase,group,r,b,pr,pb,b*pr/pb,b*ar/ab,b*vr/vb if vb>=100 else '',vb])
with open(dest/'opening-peers-2026.csv','w') as f:
 w=csv.writer(f);w.writerow(['player','id','runs','balls','first10_runs','first10_balls'])
 for (pid,nm),vals in sorted(peers.items()):
    if vals[1]>=150: w.writerow([nm,pid,*vals])
(dest/'coverage.json').write_text(json.dumps(matches,indent=2)+'\n')
