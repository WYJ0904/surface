"""Apply the Surface terrain adapter to an unmodified local Littoral 4.0 ZIP."""
import sys,hashlib,zipfile
from pathlib import Path
src=Path(sys.argv[1])
dst=Path(sys.argv[2] if len(sys.argv)>2 else 'Littoral-4.0-Surface.zip')
if src.resolve()==dst.resolve():raise ValueError('Use a separate file')
if hashlib.sha256(src.read_bytes()).hexdigest()!='82b326f0b97b8df4f51626f7eaf71a3c3465f1db8ef30daf1e299305d94f487e':
    raise ValueError('Expected the original Littoral 4.0')
def patch(f):
    f=f.replace('uniform sampler2D gtexture;', '''uniform sampler2D gtexture;
#ifdef TERRAIN
uniform sampler2D normals;
uniform sampler2D specular;
#endif''')
    f=f.replace(' float sk=lightmap.y,bl=lightmap.x;', ''' float sk=lightmap.y,bl=lightmap.x;
#ifdef TERRAIN
 // Use the atlas UV frame including flipped and rotated quads.
 vec4 sMap=texture(specular,tex);
 vec4 nMap=texture(normals,tex);
 bool mapped=sMap.g>.005 && mid!=1;
 vec3 faceN=n;
 vec2 du=dFdx(tex),dv=dFdy(tex);
 vec3 px=dFdx(rel),py=dFdy(rel);
 vec3 T=px*dv.y-py*du.y,B=py*du.x-px*dv.x;
 float handed=sign(du.x*dv.y-du.y*dv.x);
 T-=faceN*dot(T,faceN);B-=faceN*dot(B,faceN);
 if(mapped && min(dot(T,T),dot(B,B))>1e-27){
  vec2 slope=nMap.rg*2.-1.;
  float zN=sqrt(max(.015,1.-dot(slope,slope)));
  float fade=1.-smoothstep(9.,30.,length(rel));
  n=normalize(faceN*zN+handed*fade*(normalize(T)*slope.x+normalize(B)*slope.y));
 }
#endif''')
    f=f.replace('if((mid==0||mid==30','if(!mapped&&(mid==0||mid==30')
    f=f.replace(' float puddle=0.;',''' float puddle=0.;
#ifdef TERRAIN
 if(mapped){
  // Littoral ggx() squares perceptual roughness internally.
  rough=clamp(1.-sMap.r,.105,.97);
  metal=step(229.5/255.,sMap.g);
  f=mix(clamp(sMap.g,.008,.24),.04,metal);
  reflectivity=mix(smoothstep(.06,.18,f)*.19,clamp(1.08-rough*.69,.15,.948),metal);
  a*=mix(.60,1.,nMap.b);
 }
#endif''')
    f=f.replace('float pool=fbm(w.xz*.42)+wet*.248;', '''float pool=fbm(w.xz*.42)+wet*.248;
  if(mapped){
   pool+=(1.-nMap.a)*.55;
   porosity*=1.-min(.35,sMap.b*.61);
  }''')
    f=f.replace('  if(puddle>.03){','''  if(puddle>.03){
   if(mapped)n=normalize(mix(n,faceN,.85*puddle));''')
    f=f.replace(' vec3 localSpec=vec3(0.);','''#ifdef TERRAIN
 if(mapped && metal>.5){
  int metalID=int(sMap.g*255.+.5);
  vec3 conductor=metalID==230?vec3(.56,.57,.58):metalID==231?vec3(.97,.80,.33):metalID==234?vec3(.95,.64,.54):a;
  f0=mix(conductor,a,.34);
 }
#endif
 vec3 localSpec=vec3(0.);''')
    return f
with zipfile.ZipFile(src) as z,zipfile.ZipFile(dst,'w') as target:
    for info in z.infolist():
        data=z.read(info)
        if info.filename=='shaders/lib/frag.glsl':data=patch(data.decode()).encode()
        target.writestr(info,data)

