import json,base64,collections,pathlib
from shapely.geometry import shape,box,Polygon
from shapely.ops import transform,unary_union
p=pathlib.Path('out')
origin=[100.531,13.722]; region=box(-665,-665,665,665); counts=collections.Counter(); result=[]
def geom(f):
    g=transform(lambda x,y,z=None:((x-origin[0])*108150,(y-origin[1])*110630),shape(f['geometry']))
    return g if g.is_valid else g.buffer(0)
def height(g,pr):
    if pr.get('height') is not None:return float(pr['height']),'height'
    if pr.get('num_floors'):return float(pr['num_floors'])*3.2,'floors'
    a=g.area
    return (5.5 if a<35 else 8.2 if a<120 else 11.5 if a<350 else 15),'estimated'
def add(g,pr,h,base,source):
    if not g.intersects(region):return
    if g.geom_type in ['MultiPolygon','GeometryCollection']:
        for a in g.geoms:add(a,pr,h,base,source)
        return
    if g.geom_type!='Polygon' or g.area<7 or h<=base+.5:return
    g=g.simplify(.15,preserve_topology=True)
    rings=[[[round(x,2),round(y,2)] for x,y in r.coords] for r in [g.exterior,*g.interiors]]
    result.append(dict(rings=rings,height=round(h,2),base=round(base,2),area=round(g.area,1),source=source,roof=pr.get('roof_shape'),subtype=pr.get('subtype')));counts[source]+=1
byparent=collections.defaultdict(list)
for f in json.loads((p/'overture-parts.geojson').read_text())['features']:
    pr=f['properties'];g=geom(f)
    if pr.get('is_underground') or g.is_empty:continue
    base=max(0,float(pr.get('min_height') or 0));h,s=height(g,pr);add(g,pr,h,base,'part '+s);byparent[pr.get('building_id')].append((g,base,h))
for f in json.loads((p/'overture.geojson').read_text())['features']:
    pr=f['properties'];g=geom(f)
    if pr.get('is_underground') or g.is_empty:continue
    h,s=height(g,pr);ps=byparent.get(f['id'],[])
    if not ps:add(g,pr,h,0,s);continue
    add(g.difference(unary_union([a for a,b,c in ps])),pr,h,0,s)
    baseparts=unary_union([a for a,b,c in ps if b<=.1]);covered=Polygon()
    for a,b,c in sorted(ps,key=lambda x:x[1]):
        if b>.1:
            r=g.intersection(a).difference(baseparts).difference(covered);add(r,pr,min(b,h),0,'estimated support');covered=covered.union(r)
data={'origin':origin,'buildings':result,'streets':json.loads((p/'streets.json').read_text()),'counts':dict(counts)}
assert len(result)>1000
html=pathlib.Path('bangkok/realism-template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':')).replace('</','<\\/')).replace('__RENDERER__','data:text/javascript;base64,'+base64.b64encode((p/'renderer.js').read_bytes()).decode())
html=html.replace('</head>','<!-- Three.js license\n'+(p/'three-LICENSE.txt').read_text()+'\n--></head>')
(p/'bangkok-reality-lab.html').write_text(html)
print('BUILD',len(result),dict(counts))
(p/'data-summary.json').write_text(json.dumps({'geometry':len(result),'height_sources':dict(counts),'streets':{k:len(v) for k,v in data['streets'].items()}},indent=2))
