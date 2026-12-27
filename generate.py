"""Surface 1.0 | deterministic procedural material library. All coordinates wrap."""
import io,json,sys,zipfile,zlib
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
N=256
y,x=(np.indices((N,N))+.5)/N
tau=np.pi*2
out=Path(sys.argv[1] if len(sys.argv)>1 else '.')
out.mkdir(exist_ok=True,parents=True)
packs={s:zipfile.ZipFile(out/f'Surface-1.0-{s}x.zip','w') for s in [64,128]}
names=[]
def put(z,path,data):
    info=zipfile.ZipInfo(path,(2026,12,26,0,0,0))
    z.writestr(info,data)
def start(name):
    global rng
    rng=np.random.default_rng(zlib.crc32(name.encode()))
def c(code):
    return np.array(list(bytes.fromhex(code)),float)
def sat(a):return np.clip(a,0,1)
def smooth(a):
    t=sat(a)
    return t*t*(3-2*t)
def mix(a,b,t):
    if np.ndim(a)==3 or np.ndim(b)==3 or np.shape(a)==(3,) or np.shape(b)==(3,):t=np.asarray(t)[...,None]
    return a+(b-a)*t
def paint(hexcode,v):
    return c(hexcode)*(1+np.asarray(v)[...,None])
def noise(k,l=None,u=x,v=y):
    l=l or k
    a=map_coordinates(rng.normal(size=(l,k)),[v*l,u*k],order=3,mode='grid-wrap')
    return (a-a.mean())/(a.std()+1e-8)
def blur(a,r):return gaussian_filter(a,r,mode='wrap')
def fb(k=4,levels=5):
    return sum(noise(k*2**i)*.59**i for i in range(levels))*.81
def cell(k,warp=.0):
    uv=np.stack([(x+warp*fb(4))%1,(y+warp*fb(4))%1],-1)
    pts=(np.indices((k,k)).reshape(2,-1).T+rng.uniform(.04,.96,(k*k,2)))/k
    d,idx=cKDTree(pts,boxsize=1).query(uv,k=3)
    return (d[...,1]-d[...,0])*k,d[...,0]*k,rng.normal(size=k*k)[idx[...,0]]
def edge(t):return abs((t+.5)%1-.5)
def png(a):
    b=io.BytesIO()
    Image.fromarray(np.clip(a+.5,0,255).astype('uint8')).save(b,format='PNG',compress_level=4)
    return b.getvalue()
def down(a,s):
    m=N//s
    return a.reshape(s,m,s,m,*a.shape[2:]).mean((1,3))
def emit(name,rgb,h,rough,f=10,alpha=255,por=28):
    # height in 1/128 block units, DirectX +Y points down.
    assert name not in names
    names.append(name)
    h=np.asarray(h,float)+x*0
    ao=1-sat(.30*(blur(h,3)-h)+.105*(blur(h,11)-h))*.65
    rgb=np.clip(rgb*(.56+.44*ao[...,None]),0,255)
    h=h-np.percentile(h,99.95)
    for s,z in packs.items():
        H=down(h,s)
        def slope(axis):
            return (np.roll(H,1,axis)-np.roll(H,-1,axis))*(s/256)
        dx,dy=slope(1),slope(0)
        k=127.5/np.sqrt(1+dx*dx+dy*dy)
        al=down(alpha+x*0,s)
        col=down(rgb,s)
        if np.ndim(alpha)>0 and name!='glass':
            al=np.where(al>=110,255,0)
        norm=np.dstack([127.5+dx*k,127.5+dy*k,down(ao,s)*255,np.maximum(1,255+H*255/32)])
        r=sat(down(rough+x*0,s))
        # Average dielectric values separately so oxide and rock stay non-metal.
        metal=(f+x*0)>=230
        m=down(metal,s)
        spec=down((f+x*0)*metal,s)/np.maximum(m,1e-6)
        diel=down((f+x*0)*(~metal),s)/np.maximum(1-m,1e-6)
        spec=np.where(m>=.5,spec,diel)
        sm=np.dstack([255*(1-np.sqrt(r)),spec,down(por+x*0,s),r*0+255])
        for suffix,a in [('',np.dstack([col,al])),('_n',norm),('_s',sm)]:
            put(z,'assets/minecraft/textures/block/'+name+suffix+'.png',png(a))
def rock(name,base,scale=1):
    start(name)
    strata=fb(3); mineral=fb(10,4); grit=noise(118)
    ridge,rad,tint=cell(5,.025)
    cracks=sat(1-ridge/.055)*smooth(.55+.55*strata)
    split=np.tanh(strata*1.7+mineral*.56)
    vein=np.exp(-abs(strata+.2*mineral-.12)*14)
    pits=sat((-grit-.44*mineral-1.35)*.98)
    h=(.49*strata+.34*split+.35*mineral+.16*grit+.27*tint-1.25*cracks-.41*pits)*scale
    a=paint(base,.061*strata+.057*split+.063*mineral+.044*grit+.046*tint-.35*cracks-.17*pits+.12*vein)
    a+=mineral[...,None]*[3,.3,-3]
    return a,h,.68+.075*grit-.115*split
rocks={}
for name,base in dict(stone='827f7b',andesite='858480',diorite='c3c1b9',granite='a87460',calcite='e1ded2',tuff='686d64',deepslate='48474d',deepslate_top='515157',blackstone='302b34',obsidian='221d32',netherrack='793a39',end_stone='e0dda4',dripstone_block='907563',clay='a2a7b4',basalt_side='52525a',basalt_top='595862',smooth_basalt='45454d').items():
    a,h,r=rock(name,base)
    if name=='stone':h=1.33*h+.21*noise(75)
    if name in ('andesite','granite','diorite'):
        crystal,_,value=cell(25,.005)
        a*=1+.19*np.tanh(value*1.7)[...,None]
    if name in ['deepslate','basalt_side']:
        t=noise(4,19) if name=='deepslate' else noise(24,5)
        a*=1+t[...,None]*.115;h+=t*.49
    if name=='obsidian':r=r*.36
    rocks[name]=(a,h,r)
    emit(name,a,h,r)
def masonry(name,base,n=2,rows=2,stagger=True):
    start(name)
    small=rows>=4
    clay='bricks'==name
    polished=name.startswith(('polished','quartz','smooth')) or name.endswith('_tiles')
    grain=fb(16,4);chips=noise(60);cloud=fb(4)
    u=x*n+(.5*(np.floor(y*rows)%2) if stagger else 0)
    v=y*rows
    ids=(np.floor(u)%n+np.floor(v)*n).astype(int)
    tone=rng.uniform(-.135,.135,n*rows)[ids] if n*rows>1 else x*0
    rim=np.minimum(edge(u)/n,edge(v)/rows)*128
    roughness=.11 if polished else .45
    d=rim+(chips*.35+grain*.36+cloud*.31)*roughness
    gap=.83 if small else .67
    joint=smooth((d-gap+.28)/.7)
    bevel=smooth((d-gap+.36)/(1.1 if polished else 2.2))
    flaws=sat((-.27*cloud-grain-1.25)*.9)
    surface=paint(base,tone+.062*cloud+.065*grain+.032*chips-.16*flaws)
    grout=paint('bca993' if clay else '383635',.14*grain+.07*chips)
    if polished:
        surface=paint(base,tone+.037*cloud+.031*grain+.023*chips)
        grout=paint(base,.11*grain-.55)
    a=mix(grout,surface,joint)
    h=(bevel-1)*(1.24 if polished else 2.2)+(.36*grain+.15*chips+.27*cloud-.5*flaws)*(.2 if polished else .84)+tone*1.9
    r=mix(.82+chips*.04,(.3 if polished else .66)+.075*grain,bevel)
    if 'cracked' in name:
        crack=sat(1-cell(4,.024)[0]*14)*sat(.48+cloud)
        h-=crack*1.55;a*=1-.63*crack[...,None]
    if 'mossy' in name:
        moss=smooth((fb()-.3+.8*(1-bevel))*1.65)
        a=mix(a,paint('586736',.16*grain),moss);h+=moss*.8
    emit(name,a,h,r)
for key,hexcode in dict(stone_bricks='928e86',mossy_stone_bricks='888579',cracked_stone_bricks='84827d',deepslate_bricks='49484e',cracked_deepslate_bricks='44434a',tuff_bricks='777c72',polished_blackstone_bricks='403842',mud_bricks='96684a',prismarine_bricks='669f92',quartz_bricks='e7e1d9',end_stone_bricks='e1dda6').items():masonry(key,hexcode)
for key,hexcode in dict(bricks='b05c45',nether_bricks='411f2b',red_nether_bricks='751f25',deepslate_tiles='393842').items():masonry(key,hexcode,2,4)
for key,hexcode in dict(smooth_stone='afaead',polished_andesite='888986',polished_diorite='ceccc4',polished_granite='a87864',polished_deepslate='525158',polished_blackstone='39333c',polished_tuff='666c66',quartz_block_side='ede8e1',quartz_block_top='eeeae4',quartz_block_bottom='e3ded5').items():masonry(key,hexcode,1,1,False)
for name,hexcode,k in [('gravel','897e78',13),('cobblestone','838079',4),('mossy_cobblestone','848075',4),('cobbled_deepslate','484750',4),('glowstone','d69548',6)]:
    start(name)
    ridge,d,value=cell(k,.05/k)
    grit=fb(13,4);p=smooth(ridge*(4.3 if k==4 else 3))
    a=paint(hexcode,.15*value+.106*grit+.065*noise(100)-.36*(1-p))
    h=(p*.9-d*.69)*2.2+.32*grit+.16*value
    if name.startswith('mossy'):
        moss=smooth((fb()-.28+(1-p))*1.55)
        a=mix(a,paint('627443',.19*grit),moss);h+=moss*.86
    if name=='glowstone':a=mix(a,paint('fff3bc',.09*grit),p*.9)
    emit(name,a,h,.74+.09*grit)

for name,base in dict(sand='dfcb9c',red_sand='bc6936',snow='e6ecf1',powder_snow='eef4fb',sandstone='d7be91',sandstone_bottom='cfb88c',sandstone_top='e4cb9f',red_sandstone='bb6739',red_sandstone_top='c77941',red_sandstone_bottom='b35f33').items():
    start(name)
    s='snow' in name
    grains=noise(171);patch=fb();bands=noise(4,16,u=x,v=y+.016*patch)
    h=.28*patch+.19*grains+.14*bands
    shade=.042*patch+.091*grains+.026*bands
    if name.endswith('stone'):
        h+=.47*bands;shade+=.049*bands
    emit(name,paint(base,shade*(.44 if s else 1)),h,.81+.13*grains,5 if s else 9)
for name,base in dict(dirt='835539',coarse_dirt='754f39',rooted_dirt='8f5f43',mud='433a3a',dirt_path_top='aa814d',moss_block='566931',packed_mud='916c50').items():
    start(name)
    chunks=fb(7);sand=noise(127);chips,rad,tone=cell(14,.007)
    stones=smooth((.38-rad)*9)*smooth((tone-.15)*3)
    a=paint(base,.144*chunks+.11*sand+.061*noise(58))
    h=.63*chunks+.26*sand+.22*noise(52)
    if name not in ['moss_block','mud']:
        a=mix(a,paint('b69373',.126*tone+.089*sand),stones*.83);h+=stones*1.05
    emit(name,a,h,(.44 if name=='mud' else .82)+.064*chunks)
    if name=='dirt':soil=a,h
# Dense overlapping lanceolate blades or broad leaves. Draw across the torus.
def foliage(key,count,size,base,slim):
    start(key)
    level=np.zeros_like(x);val=np.zeros_like(x);alpha=np.zeros_like(x)
    for j in range(count):
        ang=rng.random()*tau
        r=rng.uniform(.6,1.3)*size
        w=r*rng.uniform(.13,.27) if slim else r*rng.uniform(.42,.72)
        d=int(r*1.3)+1
        dy,dx=np.mgrid[-d:d+1,-d:d+1]
        u=(dx*np.cos(ang)+dy*np.sin(ang))/r
        v=(dy*np.cos(ang)-dx*np.sin(ang))/w+.34*u*u
        margin=1-u*u-abs(v)**1.36
        ix=(dy+rng.integers(N))%N,(dx+rng.integers(N))%N
        rib=np.exp(-abs(v)*18)
        veins=np.cos(23*u-abs(v)*6)*.047 if not slim else 0
        tone=rng.uniform(-.26,.19)+.16*margin+.21*rib+veins-.12*u
        val[ix]=np.where(margin>0,tone,val[ix])
        level[ix]=np.where(margin>0,.12+.41*margin+.15*rib+.33*j/count,level[ix])
        alpha[ix]=np.maximum(alpha[ix],sat(margin*12))
    return paint(base,np.where(alpha>.1,val,-.34)+.055*noise(97)+.074*fb()),level+.12*noise(64),alpha
grass,gh,_=foliage('sward',6500,9,'bcbdb7',True)
emit('grass_block_top',grass,gh,.77+.075*noise(71))
border=.24+.042*noise(9,2)+.025*noise(46,2)+.03*gh
mask=smooth((border-y)*88)
for name,color,hh in [('grass_block_side',grass*[.58,.48,.29],gh),('grass_block_snow',paint('e5edf5',gh*.057),gh*.45)]:
    emit(name,mix(soil[0],color,mask),mix(soil[1],hh+.45,mask),.8)
emit('grass_block_side_overlay',grass,gh,.77+.075*noise(71),alpha=255*mask)
woods=dict(oak=('b68750','69503a'),spruce=('805533','493120'),birch=('dfc58e','e1d9c6'),dark_oak=('50321f','392515'),acacia=('b85832','655a50'),jungle=('a46946','65432e'),mangrove=('843e36','514137'),pale_oak=('e1d6c7','656161'),cherry=('e5ac9d','442a37'),poplar=('cc965d','605345'),crimson=('843d53','592133'),warped=('307870','265654'),bamboo=('c1a451','847d2d'))
for wood,(sap,bark) in woods.items():
    start(wood)
    log=wood+('_stem' if wood in ('crimson','warped') else '_log')
    # Ring direction curls around buried branch knots. Saw marks follow the fibres.
    bend=.012*noise(3,5)+.004*noise(5,12)
    knot=x*0
    for row in rng.choice(4,2,replace=False):
        ux=edge(x-rng.random());vy=(y-(row+.5)/4+.5)%1-.5
        dist=(ux/.11)**2+(vy/.051)**2
        bend+=vy*2.3*np.exp(-.59*dist)
        knot+=np.exp(-dist*3)*(1+.38*np.cos(dist*34))
    g=y+bend
    growth=np.cos(tau*(g*19+.41*noise(3,8)))
    pores=noise(7,113,x,g)
    hair=noise(21,142,x,g)
    grain=.056*growth-.119*sat((-growth-.5)*2)+.072*pores+.064*hair-.30*knot+.042*noise(6,24)+.036*noise(72,125)
    height=.128*growth+.137*pores+.088*hair-.31*knot
    row=np.floor(y*4).astype(int)
    end=edge(x+np.array([.17,.63,.37,.82])[row])
    rim=np.minimum(edge(y*4)/4,end)*128
    joint=smooth((rim-.21)/1.27)
    a=paint(sap,grain+.049*noise(2,5)+rng.uniform(-.082,.082,4)[row])
    emit(wood+'_planks',a*(.43+.57*joint[...,None]),height+1.47*joint,.51+.064*hair-.07*growth)
    if wood=='bamboo':continue
    emit('stripped_'+log,paint(sap,grain.T),height.T,.61+.065*pores.T)

    fib=noise(67,11);spall=noise(13,38)


    # Curl the cork plates around the deep longitudinal splits.
    lateral=x+.016*fb(4)+.0038*noise(13,23)
    plate=noise(17,4,lateral,y)
    vein=noise(49,9,lateral,y)
    ragged=noise(97,38,lateral,y)
    split=smooth((-.83*plate-.37*vein-.15*ragged-.54)*2.45)
    groove=smooth((-.59*vein-.44*fib-.25*ragged-.62)*3.6)
    z=.065*plate+.079*spall+.106*ragged+.085*vein+.077*noise(86)-.34*split-.19*groove+.062
    h=.27*plate+.16*spall+.26*ragged+.23*vein+.15*noise(86)-1.18*split-.54*groove
    if wood=='birch':
        flecks=sat((-noise(6,53)-1.22)*2)
        z=.04*spall+.036*fib-.71*flecks;h=.2*spall+.24*fib-.62*flecks
    emit(log,paint(bark,z),h,.77+.07*fib)
    dx=x-.5;dy=y-.5
    annulus=np.hypot(dx,dy)+.012*fb()
    rings=np.sin(tau*(annulus*17+.17*noise(4)))
    check=sat(1-abs(np.sin(np.arctan2(dy,dx)*5+.12*noise(7)))*18)*smooth((annulus-.22)*7)
    band=smooth((np.maximum(abs(dx),abs(dy))+.009*noise(16)-.423)*65)
    for stripped in (False,True):
        rim=band*int(not stripped)
        face=paint(sap,.067*rings-.113*sat((-rings-.5)*2)+.055*noise(88)-.41*check)
        emit(('stripped_' if stripped else '')+log+'_top',mix(face,paint(bark,z),rim),.18*rings-.8*check+rim*h*.56,.64+.07*rings)
for tree in list(woods)[:9]+['azalea','flowering_azalea','yellow_poplar','red_poplar','orange_poplar']:
    tone=dict(cherry='e99db6',pale_oak='a3a394',azalea='74933b',flowering_azalea='71923d',yellow_poplar='d9aa41',red_poplar='b03b28',orange_poplar='ce6628').get(tree,'afafa8')
    a,h,alpha=foliage(tree,390 if tree!='spruce' else 1250,14,tone,tree=='spruce')
    if tree=='flowering_azalea':a=mix(a,paint('e6a1cf',h*.09),smooth((fb(9)-.95)*4))
    emit(tree+'_leaves',a,h,.56+.12*noise(34),9,alpha*255,85)

# Brushed rolled plate, worn edge, scratches and selective patination.
for name,base,code,weather in [('iron_block','c5c8cc',230,0),('gold_block','ffbd36',231,0),('netherite_block','49434b',255,0)]+[(p+kind,'cf7650',234,t) for p,t in [('',0),('exposed_',.28),('weathered_',.7),('oxidized_',1)] for kind in (['copper_block','cut_copper'] if not p else ['copper','cut_copper'])]:
    start(name)
    n=2 if 'cut' in name else 1
    inset=np.minimum(edge(x*n),edge(y*n))*128/n
    bevel=smooth(inset/2.4)
    brushed=noise(5,147)
    blemish=fb(5)
    scuff=sat((-noise(4,100)-1.6)*1.5)
    for u,v in [(x,y+x),(y,x-y)]:
        scuff+=sat((-noise(9,122,u,v)-2.25)*2)
    oxide=smooth((weather-.5)*5+blemish*.98+.33*noise(47)) if 0<weather<1 else x*0+weather
    a=paint(base,.036*brushed+.031*blemish-.075*scuff-.25*(1-bevel))
    a=mix(a,paint('4c9e88',.119*blemish+.082*noise(72)),oxide)
    h=.006*brushed+.013*blemish+.09*oxide*noise(65)-.021*scuff+.61*bevel
    rough=mix((.115 if code==231 else .19)+.039*brushed+.048*scuff+.024*blemish,.63+.075*blemish,oxide)
    emit(name,a,h,np.clip(rough,.055,.89),np.where(oxide>.48,10,code),por=3)
ore=dict(coal=('211e23',12),iron=('d19870',230),gold=('f7bc40',231),copper=('dc8056',234),emerald=('24db89',29),diamond=('68e9ed',43),lapis=('2e61bb',18),redstone=('e32b23',18),quartz=('f1e6dc',11))
for mineral,(tone,code) in ore.items():
    for prefix,host in ([('nether_','netherrack')] if mineral=='quartz' else [('','stone'),('deepslate_','deepslate')]+([('nether_','netherrack')] if mineral=='gold' else [])):
        name=prefix+mineral+'_ore'
        start(name)
        matrix,z,r=rocks[host]
        d,rad,facet=cell(14,.004)
        aggregate=fb(4)+.44*noise(13)+.26*facet
        vein=smooth((aggregate-.86)*4)
        face=smooth(d*7)
        a=paint(tone,.17*facet+.06*noise(76)-.19*(1-face))
        mask=vein>.46
        if mineral=='copper':
            verdigris=fb(8)>.4
            a=np.where(verdigris[...,None],paint('49a48e',.15*facet),a)
            mask&=~verdigris
        emit(name,mix(matrix,a,vein),z+vein*(.16+.75*face+.165*facet),mix(r,.17+.072*face,vein),np.where(mask,code,10))
for name,tone,code in [('diamond_block','52d6de',43),('emerald_block','28c983',29),('lapis_block','244793',14),('amethyst_block','916acc',16),('coal_block','262428',11),('redstone_block','ae1c13',15),('raw_gold_block','dba639',231),('raw_iron_block','b69176',230),('raw_copper_block','c4764e',234)]:
    start(name)
    d,r,t=cell(7,.009);grain=fb()
    ridge=smooth(d*5)
    rim=smooth(np.minimum(edge(x),edge(y))*43)
    raw=name.startswith('raw')
    emit(name,paint(tone,.106*t+.082*grain-.185*(1-ridge)-.14*(1-rim)),(.82*ridge+.3*t+.27*grain if raw else .08*t+.04*grain+.94*rim),(.47 if raw else .16)+.05*grain,code)
for name,tone in dict(white='e1e4e6',light_gray='8e8d87',gray='414346',black='1b1c21',brown='66422d',red='a23d32',orange='d56826',yellow='ebae2d',lime='72ae37',green='52662c',cyan='247e86',light_blue='429bca',blue='354386',purple='783d98',magenta='ab439f',pink='da8198').items():
    start(name)
    grain=noise(124); cast=fb(); pock=sat((-noise(59)-1.85)*1.4)
    emit(name+'_concrete',paint(tone,.026*grain+.031*cast-.19*pock),.069*grain+.105*cast-.39*pock,.71+.056*grain)
    emit(name+'_concrete_powder',paint(tone,.12*grain+.062*cast+.079*noise(40)),.3*grain+.29*cast,.83+.054*grain)
for name,tone in dict(ice='92bee6',blue_ice='659ce5',packed_ice='9ec2f6').items():
    start(name)
    line,gap,tint=cell(3,.015)
    frost=fb()
    fracture=sat(1-line*18)*sat(.56+frost*.42)
    a=paint(tone,.061*frost+.029*tint)
    emit(name,mix(a,c('edfeff'),fracture),.073*frost-.18*fracture,.091+.026*frost,5,132+94*fracture if name=='ice' else 255,2)
start('glass')
rim=1-smooth((np.minimum(edge(x),edge(y))*128-.54)/1.1)
emit('glass',paint('e2f6fb',.023*noise(13)),.19*rim,.047,10,225*rim,0)
# Relief emblem: a cut through three offset strata.
for s,z in packs.items():
    icon=paint('202628',.044*noise(100))
    u=x-.5;v=y-.5
    for i,col in enumerate(['d98d59','e9dcc0','87b7a3']):
        t=v-(i-1)*.147
        valid=(abs(u)+abs(t)*1.66<.349)&(abs(t)<.205)
        icon=np.where(valid[...,None],paint(col,.051*noise(98)),icon)
    put(z,'pack.png',png(down(icon,128)))
    put(z,'pack.mcmeta',json.dumps({'pack':{'min_format':[104,0],'max_format':[104,0],'description':f'Surface  1.0   /   {s}x   /   Littoral 4.0   •   labPBR'}},ensure_ascii=False).encode())
    put(z,'assets/minecraft/optifine/texture.properties',b'format=lab-pbr/1.3\n')
    z.close()
(out/'textures.txt').write_text('\n'.join(sorted(names))+'\n')
print('Built',len(names),'materials in each edition')



