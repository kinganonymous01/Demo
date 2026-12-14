import osmium, json, gzip, base64, math, re, collections, pathlib
class Buildings(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.factory=osmium.geom.GeoJSONFactory()
        self.cells=collections.defaultdict(list)
        self.n=0
    def area(self,a):
        tags=a.tags
        if not (tags.get('building') or tags.get('building:part')) or tags.get('building')=='no': return
        try:
            geo=json.loads(self.factory.create_multipolygon(a))
            def num(v,default):
                if v is None:return default
                m=re.match(r'^\s*(\d+(?:\.\d+)?)',str(v))
                return float(m[1]) if m else default
            base=num(tags.get('min_height'),num(tags.get('building:min_level'),0)*3.2)
            height=max(base+1,num(tags.get('height'),num(tags.get('building:levels'),3)*3.2))
            for poly in geo['coordinates']:
                if not poly or len(poly[0])<4:continue
                ring=poly[0]; x=sum(p[0] for p in ring)/len(ring);y=sum(p[1] for p in ring)/len(ring)
                if not (100.25<=x<=100.95 and 13.45<=y<=14.05):continue
                rounded=[[[round(p[0],6),round(p[1],6)] for p in r] for r in poly]
                self.cells[f'{math.floor(x*50)},{math.floor(y*50)}'].append([rounded,round(height,1),round(base,1)])
                self.n+=1
        except Exception:pass
h=Buildings()
h.apply_file('/tmp/Bangkok.osm.pbf',locations=True,idx='flex_mem')
assert h.n>1000, f'Too few OSM buildings: {h.n}'
cells={k:base64.b64encode(gzip.compress(json.dumps(v,separators=(',',':')).encode(),compresslevel=6)).decode() for k,v in h.cells.items()}
p=pathlib.Path('bangkok/plot-studio.html')
src=p.read_text()
needle='<script type="application/json" id="osm-snapshot">{}</script>'
assert needle in src
p.write_text(src.replace(needle,'<script type="application/json" id="osm-snapshot">'+json.dumps(cells,separators=(',',':'))+'</script>'))
print('OSM buildings embedded:',h.n,'grid cells:',len(cells),'HTML bytes:',p.stat().st_size)
