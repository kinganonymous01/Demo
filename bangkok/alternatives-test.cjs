const {chromium}=require('playwright'),fs=require('fs');
(async()=>{
const b=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
const p=await b.newPage({viewport:{width:1100,height:700}});
const sources=[["Thonburi G1 (ArcGIS hosted)","https://tiles-ap1.arcgis.com/5r1YhC7SWPWzxihB/arcgis/rest/services/Thonburi_G1/SceneServer",[100.4893,13.7484]],["Thonburi G2 (ArcGIS hosted)","https://tiles-ap1.arcgis.com/5r1YhC7SWPWzxihB/arcgis/rest/services/Thonburi_G2/SceneServer",[100.4926,13.7161]],["One9Five","https://tiles-ap1.arcgis.com/0muVxdtgxSmTME3d/arcgis/rest/services/One9Five/SceneServer",[100.56825,13.75737]],["BangKok Old Town","https://services8.arcgis.com/DNeFZdA6rtbI0Fwv/arcgis/rest/services/BangKok/SceneServer",[100.50675,13.75169]],["WatModel","https://tiles.arcgis.com/tiles/T0MbiQoL4lFNJjoD/arcgis/rest/services/WatModel/SceneServer",[100.4918,13.7496]]];
let out=[];
for(let i=0;i<sources.length;i++){
try{
const response=await fetch(sources[i][1]+'?f=pjson',{signal:AbortSignal.timeout(15000)});let j=await response.json();const l=j.layers?.[0];
console.log('METADATA',sources[i][0],response.status,JSON.stringify({error:j.error,layerType:l?.layerType,store:l?.store?.version,extent:l?.fullExtent}));
if(j.error||!l){out.push({name:sources[i][0],error:j.error||'no layer'});continue;}
await p.goto('http://127.0.0.1:8000/bangkok-alternatives.html?manual=1',{waitUntil:'domcontentloaded',timeout:60000});
await p.waitForFunction(()=>window.viewer,{},{timeout:30000});
await p.selectOption('#source',String(i));await p.click('#load');
await p.waitForFunction(()=>window.meshStats?.ready||document.getElementById('status').textContent.startsWith('Dataset failed'),{},{timeout:35000}).catch(()=>{});
await p.waitForFunction(()=>window.meshStats?.loaded>0,{},{timeout:20000}).catch(()=>{});
await p.waitForTimeout(4500);
let stats=await p.evaluate(()=>({...window.meshStats,status:document.getElementById('status').textContent}));
console.log('RESULT',sources[i][0],JSON.stringify(stats));out.push({name:sources[i][0],...stats});
await p.screenshot({path:'out/source-'+i+'.png',timeout:45000});
if(stats.loaded>0){await p.evaluate(([x,y],r)=>window.viewAt(x,y,r,30,-35),sources[i][2],300).catch(()=>{});await p.waitForTimeout(5500);await p.screenshot({path:'out/close-'+i+'.png',timeout:45000});}
}catch(e){console.log('FAIL',sources[i][0],String(e));out.push({name:sources[i][0],error:String(e)});}
}
fs.writeFileSync('out/results.json',JSON.stringify(out,null,2));await b.close();
})().catch(e=>{console.error(e);process.exitCode=1});