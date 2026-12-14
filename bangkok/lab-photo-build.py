from pathlib import Path
import json,base64,io
from PIL import Image,ImageEnhance
s=Path('base/bangkok-reality-lab.html').read_text()
spec=[('office-blue','1324206601',[(2832,495),(3176,570),(3182,816),(2833,751)],'3675713/66',7),('office-silver','1014900570',[(765,761),(1353,690),(1333,1005),(673,1056)],'2817958/113',7),('residential','1324206601',[(3445,812),(3694,735),(3714,1067),(3448,1103)],'3675713/66',6)]
patches=[]
for name,id,pts,link,floors in spec:
    p=Path('photos')/(id+'.jpg')
    ul,ur,lr,ll=pts
    im=Image.open(p).convert('RGB').transform((512,512),Image.Transform.QUAD,(*ul,*ll,*lr,*ur),Image.Resampling.BICUBIC)
    im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.18)).enhance(.88)
    bio=io.BytesIO();im.save(bio,'JPEG',quality=91)
    patches.append(dict(name=name,url='data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode(),source='https://kartaview.org/details/'+link,floors=floors))
def rep(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b,1)
rep('<script type="application/json" id="data">','<script type="application/json" id="photo-data">'+json.dumps(patches)+'</script><script type="application/json" id="data">')
rep('<h3>Visual quality check','<label><input id="photomats" type="checkbox" checked> Photo-derived façade materials</label><h3>Visual quality check')
rep('Approximate façade materials, roofs and unknown heights.','Representative (not building-matched) adapted façade samples © Grab and KartaView Contributors, <a href="https://kartaview.org/details/3675713/66">photo A</a>, <a href="https://kartaview.org/details/2817958/113">photo B</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Perspective cropped and colour adjusted. Approximate roofs and unknown heights.')
rep('let plot=[]','let photoEnabled=true,photoReady=0;let plot=[]')
rep('const roofs=[','const photoPatches=JSON.parse($("photo-data").textContent);for(const pp of photoPatches){const t=new T.TextureLoader().load(pp.url,()=>{photoReady++});t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;facades.push(standard(0xffffff,{map:t,roughness:.67,metalness:.04}));}const roofs=[')
rep('if(h>65)k=rnd(i,11)>.48?3:7;else if(h<14)k=[0,1,2,5,6][Math.floor(rnd(i,5)*5)];let tileH=(h>65?3.65:h>20?3.2:3)*4,tileW=[3,7].includes(k)?7.5:10;', 'if(h>65){let q=rnd(i,11);k=photoEnabled&&q<.65?(q<.32?8:9):(q>.48?3:7)}else if(h<14)k=[0,1,2,5,6][Math.floor(rnd(i,5)*5)];else if(photoEnabled&&rnd(i,6)<.45)k=10;let tileH=k>=8?3.2*photoPatches[k-8].floors:(h>65?3.65:h>20?3.2:3)*4,tileW=k>=8?15:[3,7].includes(k)?7.5:10;')
rep("document.querySelectorAll('[data-range]').forEach(b=>b.onclick=()=>look(+b.dataset.range));","$('photomats').onchange=()=>{photoEnabled=$('photomats').checked;rebuild();};document.querySelectorAll('[data-range]').forEach(b=>b.onclick=()=>{let d=+b.dataset.range;if(!finished)target=d<=200?[150,6,150]:[0,0,0];look(d)});")
rep('controls.enabled=false;camera.position.set','controls.enabled=false;controls.enableDamping=false;controls.target.y=0;camera.position.set')
rep('camera.lookAt(controls.target.x,0,controls.target.z);refreshPlot()','camera.lookAt(controls.target.x,0,controls.target.z);controls.update();refreshPlot()')
rep('draw=false;finished=true;controls.enabled=true;','draw=false;finished=true;controls.enabled=true;controls.enableDamping=true;')
rep('triangles:renderer.info.render.triangles','photoReady,photoEnabled,triangles:renderer.info.render.triangles')
Path('out').mkdir(exist_ok=True)
Path('out/bangkok-reality-lab.html').write_text(s)
