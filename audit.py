"""Structural and material checks for the two archives."""
import io,json,sys,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
def audit(res):
    z=zipfile.ZipFile(root/f'Surface-1.0-{res}x.zip')
    assert z.testzip() is None
    assert len(z.namelist())==len(set(z.namelist()))
    assert json.loads(z.read('pack.mcmeta'))['pack']['min_format']==[104,0]
    assert z.read('assets/minecraft/optifine/texture.properties').strip()==b'format=lab-pbr/1.3'
    keys=sorted(p.rsplit('/',1)[-1][:-4] for p in z.namelist() if '/textures/block/' in p and not p.endswith(('_s.png','_n.png')))
    assert len(keys)==217
    for key in keys:
        a,n,s=[np.array(Image.open(io.BytesIO(z.read('assets/minecraft/textures/block/'+key+suffix+'.png'))),dtype=float) for suffix in ['','_n','_s']]
        assert all(im.shape==(res,res,4) for im in [a,n,s])
        assert n[...,3].min()>=1 and np.max(np.linalg.norm(n[...,:2]/127.5-1,axis=2))<1.01
        assert s[...,1].min()>0 and s[...,3].min()==255
        if key in ['gold_block','iron_block','copper_block']:
            assert (s[...,1]==dict(gold_block=231,iron_block=230,copper_block=234)[key]).all()
        if key in ['iron_ore','gold_ore','copper_ore']:assert .01<(s[...,1]>=230).mean()<.65
        if key in ['stone','sand','gravel','grass_block_top','dirt','snow']:
            for dim in (0,1):
                diff=abs(a-np.roll(a,1,dim))[...,:3].mean(2).mean(1-dim)
                assert diff[0]<2*diff.mean(),(key,dim,diff[0]/diff.mean())
        if key in ['stone','oak_planks','iron_block','grass_block_top','gravel','bricks']:
            print(res,key,'normal std, height range, smoothness range:',round(n[...,:2].std(),2),int(np.ptp(n[...,3])),int(np.ptp(s[...,0])))
    return keys
assert audit(128)==audit(64)
print('PASS • 217 matching triples per edition')
