import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import mobs,json,collections
from PIL import Image
S=(sys.argv[1] if len(sys.argv)>1 else '.')+'/'
for f in mobs.ALL:
    m=f();m.pack();a=m.paint();lo,hi=m.bounds()
    import numpy as np
    big=[r for r in m.report if r[4]>=20]
    print(m.name,sum(1 for _ in m.cubes()),len(m.bones),m.tex,(hi-lo).round(1),lo.round(1),collections.Counter(r[5] for r in big))
    json.dump(m.geo('geometry.ot.'+m.name),open(S+m.name+'.geo.json','w'));Image.fromarray(a).save(S+m.name+'.png')
