# real map -> the club's own frame (metres, club courts axis-aligned as in ops/club3d.py)
import json,math,pickle
import numpy as np
la,lo=23.6550816,58.2070512; TH=math.radians(26.9); K=math.cos(math.radians(la))*111320
c0=np.array([(63.3+83.3)/2,(127.7+117.6)/2]); L0=np.array([32.5,32.2]); R=np.array([[math.cos(TH),-math.sin(TH)],[math.sin(TH),math.cos(TH)]])
def w(g): a=np.array([((p['lon']-lo)*K,(p['lat']-la)*110900) for p in g]); return np.round((a-c0)@R.T+L0,1)
J=lambda n:json.load(open(n+'.json'))['elements']
roads=[(e['tags']['highway'],e['tags'],w(e['geometry']).tolist()) for e in J('roads') if len(e.get('geometry',[]))>1 and e['tags']['highway'] not in('footway','path','steps','cycleway')]
build=[(e['tags'],w(e['geometry']).tolist()) for e in J('build') if len(e.get('geometry',[]))>3]
land=[(e['tags'],w(e['geometry']).tolist()) for e in J('land') if len(e.get('geometry',[]))>1]
json.dump(dict(roads=[(a,{k:v for k,v in t.items() if k in('name:en','lanes','oneway','bridge','layer','service')},g) for a,t,g in roads],build=[({k:v for k,v in t.items() if k in('building','building:levels','height')},g) for t,g in build],land=[({k:v for k,v in t.items() if k in('natural','landuse','leisure','waterway','amenity')},g) for t,g in land]),open('map.json','w'),separators=(',',':'))
