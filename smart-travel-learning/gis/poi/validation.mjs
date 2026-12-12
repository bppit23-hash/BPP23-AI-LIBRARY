// Build 03.1C — geographic validation, GeoJSON longitude/latitude.
function ringContains(ring, point) {
 const [x,y]=point; let inside=false;
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const [a,b]=ring[i], [c,d]=ring[j];
  if((b>y)!==(d>y) && x<(c-a)*(y-b)/(d-b)+a) inside=!inside;
 }
 return inside;
}
export function containsPoint(geometry, point){
 if(!Array.isArray(point)||point.length!==2||!point.every(Number.isFinite)||Math.abs(point[0])>180||Math.abs(point[1])>90)return false;
 const polygons=geometry?.type==="Polygon"?[geometry.coordinates]:geometry?.type==="MultiPolygon"?geometry.coordinates:[];
 return polygons.some(p=>p.length>0&&ringContains(p[0],point)&&!p.slice(1).some(r=>ringContains(r,point)));
}
export function validatePOI(registry, geojson){
 const feature=geojson.features.find(f=>String(f.properties.code)===String(registry.provinceCode));
 if(!feature)throw Error("Province not found");
 const counts=new Map();
 for(const p of registry.places)counts.set(p.id,(counts.get(p.id)||0)+1);
 return registry.places.map(p=>{
 const errors=[];
 if(!p.id||counts.get(p.id)!==1)errors.push("invalid-id");
 if(p.status!=="verified")errors.push("unverified");
 if(typeof p.source!=="string"||!/^https:\/\//i.test(p.source))errors.push("missing-source");
 if(!containsPoint(feature.geometry,p.coordinates))errors.push("outside-or-invalid-coordinate");
 return {id:p.id,valid:errors.length===0,errors};
 });
}
