import csv,collections,math,json,sys
G='/home/user/dl/g26/'; DAY='20261210'; WD=2  # Wednesday
def rd(f): return csv.DictReader(open(G+f,encoding='utf-8-sig'))
act=set()
for c in rd('calendar.txt'):
    if c['start_date']<=DAY<=c['end_date'] and c[['monday','tuesday','wednesday','thursday','friday','saturday','sunday'][WD]]=='1': act.add(c['service_id'])
for c in rd('calendar_dates.txt'):
    if c['date']==DAY: (act.add if c['exception_type']=='1' else act.discard)(c['service_id'])
routes={r['route_id']:r for r in rd('routes.txt')}
trips={}; shp=collections.defaultdict(collections.Counter)
for t in rd('trips.txt'):
    if t['service_id'] in act: trips[t['trip_id']]=t; shp[t['route_id']][t['shape_id']]+=1
first={}
for s in rd('stop_times.txt'):
    if s['trip_id'] in trips and s['stop_sequence'] in ('0','1') and s['trip_id'] not in first: first[s['trip_id']]=int(s['departure_time'][:2])
pts=collections.defaultdict(list)
for p in rd('shapes.txt'): pts[p['shape_id']].append((int(p['shape_pt_sequence']),float(p['shape_pt_lat']),float(p['shape_pt_lon'])))
def hav(a,b):
    R=6371000;la1,lo1,la2,lo2=map(math.radians,(a[0],a[1],b[0],b[1]))
    return 2*R*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
def dp(P,eps):
    if len(P)<3: return P
    a,b=P[0],P[-1]; kx=math.cos(math.radians(a[0]))*111320; ky=110540
    ax,ay,bx,by=a[1]*kx,a[0]*ky,b[1]*kx,b[0]*ky; dx,dy=bx-ax,by-ay; L=math.hypot(dx,dy) or 1
    dm,im=0,0
    for i,p in enumerate(P[1:-1],1):
        d=abs(dy*(p[1]*kx-ax)-dx*(p[0]*ky-ay))/L
        if d>dm: dm,im=d,i
    return dp(P[:im+1],eps)[:-1]+dp(P[im:],eps) if dm>eps else [a,b]
out=[]
for rid,cnt in shp.items():
    r=routes[rid]; n=sum(cnt.values())
    sid=cnt.most_common(1)[0][0]; P=[(a,b) for _,a,b in sorted(pts[sid])]
    L=sum(hav(P[i],P[i+1]) for i in range(len(P)-1)); D=hav(P[0],P[-1])
    hrs=collections.Counter(first[t] for t,tt in trips.items() if tt['route_id']==rid and t in first)
    peak=max(hrs.get(h,0) for h in range(6,20)) if hrs else 0
    day=sum(hrs.get(h,0) for h in range(7,19))/12
    kind=rid.split('_')[1]
    # second shape (other direction) for drawing
    shapes=[s for s,_ in cnt.most_common(2)]
    lines=[[[round(a,5),round(b,5)] for a,b in dp([(a,b) for _,a,b in sorted(pts[s])],12)] for s in shapes]
    out.append(dict(id=rid,name=r['route_short_name'],long=r['route_long_name'],kind=kind,color='#'+r['route_color'],trips=n,peak_hr=peak,day_hr=round(day,1),km=round(L/1000,1),straight=round(D/L,2) if L else 0,lines=lines))
for o in out:
    if o['kind']=='nightbus': o['cls']='night'
    elif o['day_hr']>=5 or o['kind'] in('trol','expressbus') and o['day_hr']>=3: o['cls']='main'
    else: o['cls']='minor'
json.dump(out,open('/home/user/aruodas/transit/routes_raw.json','w'),ensure_ascii=False)
out.sort(key=lambda o:-o['day_hr'])
print(len(out),collections.Counter(o['cls'] for o in out))
for o in out[::6]: print(o['name'],o['kind'],o['cls'],o['day_hr'],o['peak_hr'],o['km'],o['straight'],o['long'][:40])
