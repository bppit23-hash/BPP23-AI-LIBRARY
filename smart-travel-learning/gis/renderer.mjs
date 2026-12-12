/* BPP23 GIS renderer — educational base map, not navigation */
export function renderProvince(data,code,mono=false){
 const f=data.features.find(f=>String(f.properties.code)===String(code));
 if(!f)throw Error("Province not found");
 const polys=f.geometry.type==="Polygon"?[f.geometry.coordinates]:f.geometry.type==="MultiPolygon"?f.geometry.coordinates:null;
 if(!polys)throw Error("Unsupported geometry");
 const pts=polys.flat(2);let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity;
 for(const [x,y] of pts){if(!Number.isFinite(x)||!Number.isFinite(y))throw Error("Invalid coordinate");minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y)}
 const cos=Math.cos((minY+maxY)/2*Math.PI/180),w=(maxX-minX)*cos,h=maxY-minY;
 if(!(w>0&&h>0))throw Error("Empty extent");
 const scale=Math.min(1000/w,570/h),ox=(1400-w*scale)/2,oy=110+(570-h*scale)/2;
 const project=([x,y])=>[ox+(x-minX)*cos*scale,oy+(maxY-y)*scale];
 const path=polys.map(p=>p.map(r=>r.map((c,i)=>(i?"L":"M")+project(c).map(v=>v.toFixed(3)).join(" ")).join(" ")+" Z").join(" ")).join(" ");
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&apos;"}[c]));
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="990" viewBox="0 0 1400 990"><title>'+esc(f.properties.name_th)+'</title><rect width="1400" height="990" fill="white"/><rect x="35" y="35" width="1330" height="920" rx="16" fill="none" stroke="'+(mono?"#222":"#32665c")+'" stroke-width="2"/><g font-family="Tahoma, sans-serif" fill="#222"><text x="700" y="85" text-anchor="middle" font-size="38">แผนที่อ้างอิง จังหวัด'+esc(f.properties.name_th)+'</text><path d="'+path+'" fill="'+(mono?"white":"#d8e8c7")+'" stroke="'+(mono?"#222":"#285c50")+'" stroke-width="2" fill-rule="evenodd"/><path d="M1280 180 L1280 120 L1268 140 M1280 120 L1292 140" stroke="#222" stroke-width="3" fill="none"/><text x="1280" y="110" text-anchor="middle" font-size="22">N</text><text x="700" y="750" text-anchor="middle" font-size="25">ขอบเขตจังหวัด • แผนที่เพื่อการเรียนรู้ ไม่ใช่เพื่อการนำทาง</text><text x="700" y="795" text-anchor="middle" font-size="20">GeoThai v2026.12.7 — OCHA COD-AB / Royal Thai Survey Department</text><text x="700" y="830" text-anchor="middle" font-size="18">Adapted: projected and styled • CC BY 3.0 IGO; names/codes CC BY 4.0</text><text x="700" y="865" text-anchor="middle" font-size="16">creativecommons.org/licenses/by/3.0/igo/ • creativecommons.org/licenses/by/4.0/</text><text x="700" y="895" text-anchor="middle" font-size="16">github.com/GeoThai/boundaries • BPP23 AI Development Team 2027</text></g></svg>';
 return {svg,path,project,code:String(code),name:f.properties.name_th};
}
export function downloadBlob(blob,name){const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000)}
export async function pngBlob(svg){const url=URL.createObjectURL(new Blob([svg],{type:"image/svg+xml;charset=utf-8"}));try{const img=new Image();img.src=url;await img.decode();const canvas=document.createElement("canvas");canvas.width=3508;canvas.height=2480;canvas.getContext("2d").drawImage(img,0,0,3508,2480);return await new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(Error("PNG failed")),"image/png"))}finally{URL.revokeObjectURL(url)}}
