import csv,collections,json
G='/home/user/dl/g26/'
def rd(f): return csv.DictReader(open(G+f,encoding='utf-8-sig'))
R={r['id']:r for r in json.load(open('transit.json'))['rows']}
DAY='20261210';act=set()
for c in rd('calendar.txt'):
    if c['start_date']<=DAY<=c['end_date'] and c['wednesday']=='1': act.add(c['service_id'])
for c in rd('calendar_dates.txt'):
    if c['date']==DAY: (act.add if c['exception_type']=='1' else act.discard)(c['service_id'])
tr={t['trip_id']:t['route_id'] for t in rd('trips.txt') if t['service_id'] in act}
dep=collections.Counter(); lines=collections.defaultdict(set)
for s in rd('stop_times.txt'):
    rid=tr.get(s['trip_id'])
    if rid and '07'<=s['departure_time'][:2]<'19':
        dep[s['stop_id']]+=1; lines[s['stop_id']].add(R[rid]['name'])
st={s['stop_id']:s for s in rd('stops.txt')}
out=[dict(id=k,name=st[k]['stop_name'],lat=round(float(st[k]['stop_lat']),5),lng=round(float(st[k]['stop_lon']),5),per_hr=round(v/12,1),lines=sorted(lines[k],key=lambda x:(len(x),x))) for k,v in dep.items() if k in st]
json.dump(out,open('stops.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),sorted(out,key=lambda o:-o['per_hr'])[:3])
