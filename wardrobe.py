"""Illustrated sets for the small inventory cards and full-size previews."""
import math
import pygame as p

# silhouette, ornament, edge, body, accent
SETS = [
    [('sail','ribbon','edffff','24c6db','7beaff'),
     ('shell','pearl','fff4e8','f098be','b79eff'),
     ('wave','halo','b2fff0','12a385','8affbc'),
     ('tower','beacon','fff6c1','e13746','ffb754'),
     ('trident','crown','77fdff','125bbb','ffcf47')],
    [('leaf','vine','eaffa1','53b641','c5ff76'),
     ('needle','lamp','fff9a9','df9429','fff674'),
     ('echo','halo','83ffeb','087e89','54ffd2'),
     ('branch','flower','ffd8cc','a74844','ff95bc'),
     ('antlers','tree','e9ffad','008463','ffe07d')],
    [('cog','gear','ffe994','b8782c','ffcb62'),
     ('hook','wheel','defbff','486483','83c9ff'),
     ('needle','clock','fff6d8','c83242','ffa185'),
     ('pages','scroll','fff9df','b08968','fff1c6'),
     ('hour','hourglass','91f8ff','4738ac','ffd17e')],
    [('flame','ember','ffde74','ff4728','ff904c'),
     ('chunk','chain','bbc6d9','363450','ffb044'),
     ('column','rune','b2fffa','20526b','5fffff'),
     ('shards','eye','f799ff','56208c','ef81ff'),
     ('dragon','wings','fff28a','df1546','ffab38')],
    [('petal','flower','fff0b0','ff7c89','ffb67b'),
     ('star','star','fdd6ff','974edb','e9a1ff'),
     ('feather','vine','fff1fb','e84391','ffa8da'),
     ('moon','halo','fffad1','7976cf','bfcfff'),
     ('lotus','petals','fffcd4','bb238d','ffdb79')],
    [('arrow','fins','cfffff','2374ec','63edff'),
     ('cluster','star','fffed8','7356d5','f4cfff'),
     ('crystal','rainbow','e8ffff','35c9ba','ff77ae'),
     ('orbit','void','b7aaff','402880','a88bff'),
     ('nova','galaxy','ffdfed','224eae','ffa7ce')],
]
BOSSES = [
    ('melon','seeds','ffb8ad','ed284f','95ef6e'),
    ('cheese','holes','fff1a0','ef932c','ffdb63'),
    ('drip','sprinkles','fff0f8','fb62ab','75f7f0'),
    ('ice','snow','c0eeff','243295','7ef6ff'),
    ('lava','cracks','fff188','ee3516','ff9526'),
    ('prism','rainbow','fffffc','5bdbea','ff96e5'),
    ('eclipse','void','ffa6ed','5723a1','ff81df'),
    ('pumpkin','lamp','ffdc70','e86319','aaff79'),
    ('engine','gear','ddf8ff','4d7193','fbb05c'),
    ('cactus','flower','c1fc9d','1c9a67','ff89b4'),
    ('pizza','spots','fff498','ff9c32','ff794c'),
    ('planet','planet','ffeabe','cc6d5a','ffe196'),
    ('atom','reactor','f6ffba','83ce25','b0ff52'),
    ('rift','halo','fac4ff','8d35ff','82ddff'),
    ('iris','eye','e2ffff','00aac6','ffb6ab'),
    ('bolt','rune','ffebce','fb5165','ffff8b'),
    ('scale','scales','ffe392','ab174f','ff7c52'),
]
# Edges run from tip to guard in sprite coordinates.
SIL = {
 'feather':[(14,-22),(16,-4),(6,3),(15,0),(7,13),(-4,21),(-5,31),(-12,23),(-15,8),(-8,12),(-11,1),(-1,-10)],
 'engine':[(0,-21),(7,-17),(6,-8),(15,-8),(15,22),(8,29)],
 'rift':[(0,-24),(12,-11),(5,-1),(15,-6),(10,13),(17,5),(12,25),(5,30)],
 'ice':[(16,-22),(-4,-16),(-18,-1),(-11,-1),(-19,16),(-11,12),(-12,25),(6,32),(13,15),(-1,20),(-4,6),(0,-8)],
 'lava':[(0,-23),(8,-16),(15,3),(12,7),(15,16),(7,28)],
 'scale':[(0,-23),(15,-5),(8,-5),(18,9),(9,9),(18,22),(5,31)],
 'eclipse':[(0,-23),(10,-10),(21,-12),(12,2),(22,12),(11,12),(5,31)],
 'prism':[(0,-23),(18,-3),(15,9),(6,28)],
 'sail':[(15,-23),(13,-8),(10,4),(3,21),(5,30),(-8,30),(-13,15),(-11,3),(-4,-9)],
 'wave':[(10,-23),(17,-9),(13,1),(3,9),(1,15),(9,18),(6,30),(-6,30),(-14,21),(-12,10),(-1,0),(9,-9)],
 'hook':[(-14,-21),(6,-20),(17,-9),(17,6),(7,19),(5,29),(-6,29),(-9,12),(5,0),(6,-8)],
 'moon':[(13,-23),(0,-18),(-12,-7),(-18,10),(-15,23),(-6,32),(8,31),(16,19),(6,21),(-1,16),(-3,6),(0,-7)],
 'chunk':[(-14,-14),(9,-22),(16,-9),(13,2),(18,9),(10,29),(-8,29),(-17,11),(-11,6)],
 'flame':[(2,-24),(9,-5),(17,-12),(13,5),(18,11),(13,23),(5,30),(-8,30),(-18,16),(-17,-2),(-10,6),(-10,-6)],
 'bolt':[(10,-24),(-16,4),(-4,4),(-17,23),(-5,21),(-6,32),(5,32),(19,6),(7,7),(18,-9),(6,-5)],
 'blade':[(0,-22),(9,-6),(9,28)],
 'shell':[(0,-18),(9,-17),(11,-13),(16,-12),(18,-4),(20,-1),(17,10),(5,29)],
 'tower':[(0,-22),(11,-12),(7,-11),(7,0),(12,1),(8,5),(12,29)],
 'leaf':[(0,-23),(3,-9),(11,-14),(9,0),(17,-5),(14,7),(20,5),(12,19),(4,29)],
 'needle':[(0,-24),(4,-4),(3,20),(6,29)],
 'echo':[(0,1),(6,-12),(14,-22),(9,0),(17,-7),(12,19),(5,30)],
 'branch':[(0,-23),(5,-1),(11,4),(15,-15),(19,1),(7,19),(6,29)],
 'antlers':[(0,-24),(7,-2),(6,10),(13,2),(14,-15),(17,-6),(22,-11),(19,5),(8,21),(6,31)],
 'cog':[(0,-21),(10,-12),(9,-7),(15,-7),(15,0),(10,0),(10,6),(15,6),(15,13),(9,13),(7,28)],
 'pages':[(0,-12),(18,-18),(17,20),(6,29)],
 'hour':[(0,-17),(17,-17),(16,-11),(4,4),(4,9),(17,24),(17,28),(6,29)],
 'column':[(0,-21),(10,-15),(10,0),(15,-4),(15,18),(6,29)],
 'shards':[(0,-24),(6,-8),(4,12),(15,-15),(18,-4),(10,21),(5,30)],
 'petal':[(0,-11),(8,-19),(17,-14),(19,0),(11,15),(4,30)],
 'star':[(0,-24),(6,-6),(20,0),(7,6),(5,28)],
 'lotus':[(0,-22),(7,-7),(5,16),(15,-11),(18,3),(12,18),(20,11),(16,25),(5,29)],
 'arrow':[(0,-24),(17,7),(6,1),(5,26)],
 'cluster':[(0,-21),(5,-4),(4,18),(12,-4),(13,12),(17,4),(17,19),(6,29)],
 'crystal':[(0,-23),(18,-3),(15,9),(6,28)],
 'orbit':[(0,-23),(5,-7),(6,26)],
 'nova':[(0,-24),(5,-5),(13,-12),(10,0),(21,6),(8,12),(15,22),(4,19),(5,28)],
 'melon':[(0,-19),(16,3),(18,16),(12,26),(5,29)],
 'cheese':[(0,-20),(7,-15),(16,17),(15,30)],
 'drip':[(0,-19),(11,-16),(15,-9),(14,16),(8,22),(5,30)],
 'pumpkin':[(0,-21),(3,-12),(14,-9),(19,3),(18,15),(9,27)],
 'cactus':[(0,-21),(6,-16),(6,6),(12,5),(12,-6),(18,-6),(18,11),(6,16),(6,29)],
 'pizza':[(0,-22),(19,21),(17,28),(6,30)],
 'planet':[(0,-21),(4,-5),(5,29)],
 'atom':[(0,-22),(12,-16),(6,3),(16,-2),(12,16),(5,29)],
 'iris':[(0,-23),(7,-8),(16,2),(9,17),(4,29)],
 'dragon':[(0,-24),(10,-3),(16,-13),(16,2),(11,13),(19,9),(10,22),(5,30)],
 'trident':[(0,-24),(6,-9),(3,-10),(3,14),(12,8),(14,-6),(10,-4),(17,-18),(21,-2),(18,-5),(17,15),(5,23),(5,30)]
}

def paint(s,design):
    form,motif,edge,body,trim=design
    edge,body,trim=['#'+v for v in (edge,body,trim)]
    ink='#161128'
    shadow=p.Color(body).lerp(ink,.52)
    def pt(x,y):return round(96+x*4),round(104+y*4)
    def poly(c,*pts):p.draw.polygon(s,c,[pt(*v) for v in pts])
    def line(c,w,*pts):p.draw.lines(s,c,False,[pt(*v) for v in pts],round(w*4))
    def dot(c,x,y,r,w=0):p.draw.circle(s,c,pt(x,y),round(4*r),round(4*w))
    def gem(c,x,y,r):
        poly(c,(x,y-r),(x+r,y),(x,y+r),(x-r,y))
        poly(edge,(x,y-r),(x,y),(x-r,y))
    def star(x,y,r,c):
        poly(c,*[(x+math.sin(j*math.pi/4)*a,y-math.cos(j*math.pi/4)*a) for j,a in enumerate([r,r*.28]*4)])
    def ring(x,y,r):
        dot(ink,x,y,r+1);dot(trim,x,y,r);dot(shadow,x,y,r-3)
    # Different grips and end ornaments stay legible when scaled down.
    poly(ink,(-7,27),(7,27),(6,64),(0,70),(-6,64))
    poly(shadow,(-5,30),(5,30),(4,63),(-4,63))
    for j in range(3):
        y=37+j*8
        if motif in ('ribbon','flower','vine','snow','pearl','rune'):
            line(trim,3,(-5,y+5),(5,y))
        elif motif in ('gear','clock','beacon','chain','holes','seeds','scroll'):
            line(trim,3,(-5,y),(5,y))
        else: gem(body,0,y+3,4)
    if motif in ('halo','void','wheel','pearl','clock','planet','gear','ribbon'):
        ring(0,63,7)
    else:gem(trim,0,63,8)
    path=SIL[form]
    if min(x for x,y in path)>=0:
        poly(body,*path,*[(-x,y) for x,y in path[:0:-1]])
        poly(shadow,*path,(0,path[-1][1]))
        line(edge,2,*[(-x,y) for x,y in path])
        line(trim,1.3,*path)
        if form not in ('echo','trident','hour','antlers','lotus','cluster'):
            poly(edge,path[0],(-3,8),(0,21))
    else:
        poly(body,*path)
        line(edge,2,*path)
        if form=='moon':line(trim,2,(-5,-10),(-12,8),(-9,21),(-1,27))
        elif form=='sail':poly(edge,(15,-23),(-7,8),(-6,26))
        elif form=='wave':line(trim,2,(11,-12),(6,-2),(-8,12),(-3,25))
    if form=='trident':
        for d in (-1,1):
            line(trim,2,(0,27),(0,18),(d*14,10),(d*17,-12))
    if form=='shell':
        for x in (-13,-7,0,7,13):line(edge,1.7,(0,24),(x,-12+abs(x)*.5))
    if form=='tower':
        poly(edge,(-7,-10),(7,-10),(7,0),(-7,0))
        for y in (6,18):line(edge,4,(-8,y+5),(8,y))
        dot('#ffe666',0,-6,4)
    if form=='crystal':
        for j,c in enumerate(('#ff6285','#ffbd5b','#fcff83','#60fdb1','#7fa4ff','#cf80fc')):
            y=-10+j*5
            w=(7,12,16,14,12,10)[j]
            poly(c,(-w,y),(w,y-4),(w,y+1),(-w,y+5))
    if form=='prism':
        for c,pts in [('#fc70c5',[(-17,-3),(0,-22),(-7,4)]),('#9165ff',[(-17,-3),(-7,4),(0,24)]),('#51ffdb',[(0,-21),(16,-3),(7,4)]),('#ffcb64',[(16,-3),(7,4),(0,24)]),('#fcfaff',[(0,-21),(7,4),(-7,4)]),('#8ed5ff',[(-7,4),(7,4),(0,24)])]:poly(c,*pts)
        star(-12,-3,8,'white')
    if form=='hour':
        for d in (-1,1):line(trim,2,(d*16,-16),(d*16,24))
        poly(trim,(-10,-8),(10,-8),(0,5));poly(trim,(-9,22),(9,22),(0,14))
    if form=='ice':
        star(8,5,9,trim);star(14,-6,4,'white')
    if form=='engine':
        for y in (-2,7,16):
            line(edge,2,(-11,y),(11,y))
            dot(ink,0,y,3)
    if form=='feather':line(edge,1.8,(-9,27),(-3,6),(14,-22))
    if form=='pages':
        for y in (-3,4,11):
            for d in (-1,1):line(trim,2,(d*4,y),(d*14,y-3))
    if form=='pumpkin':
        for d in (-1,1): poly(ink,(d*12,-1),(d*4,5),(d*11,5))
        line(ink,3,(-10,11),(-3,15),(1,11),(5,15),(10,11))
    if form=='chunk':
        for x,y in [(-8,-7),(8,15),(0,3)]:gem(trim,x,y,3)
    if form=='flame':
        poly(edge,(0,23),(-11,9),(-4,12),(0,-10),(4,9),(11,4))
    if form=='scale':
        for y in (0,11,22):line(trim,2,(-9,y-7),(0,y),(9,y-7))
    if form=='moon':
        star(8,5,9,trim);star(14,-6,4,'white')
    if motif in ('spots','seeds','holes','sprinkles'):
        for j,(x,y) in enumerate([(0,-3),(-6,9),(6,12),(-2,20)]):
            if motif=='sprinkles':line(trim if j%2 else '#ffe359',3,(x-3,y-3),(x+2,y))
            else:dot({'spots':'#dc362d','holes':'#bf6822','seeds':ink}[motif],x,y,2 if motif=='seeds' else 4)
    if motif in ('void','planet','galaxy','reactor','eye','clock'):
        ring(0,4,14)
        if motif=='eye':
            dot(edge,0,4,10);dot(body,0,4,8);dot(ink,0,4,5);dot('white',-3,1,2)
        elif motif=='clock':line('white',2,(0,-4),(0,4),(6,8))
        elif motif=='reactor':
            for j in range(3):
                a=j*math.tau/3
                poly(body,(0,4),*[(10*math.cos(a+b),4+10*math.sin(a+b)) for b in (0,.5,1)])
        else:
            dot(ink if motif=='void' else body,0,4,10)
            line(edge,3,(-21,13),(-9,11),(15,0),(21,-5))
    if motif in ('cracks','rune','scales','tree','wings'):
        line(trim,2,(0,-10),(-4,4),(4,1),(-1,17))
    if motif=='pearl':
        dot('#fff8e6',0,13,7);dot('#ffa6ca',2,14,4);dot('white',-2,10,3)
    if motif in ('crown','tree','wings','scales','petals','galaxy'):
        for d in (-1,1):
            poly(trim,(0,29),(d*22,13),(d*18,29),(d*9,37),(0,31))
            poly(body,(d*5,29),(d*19,20),(d*14,29))
            gem(trim,d*17,38,4)
    elif motif=='ribbon':
        poly(trim,(2,28),(-20,32),(-11,41),(-20,52),(-6,44),(-7,36))
        line(edge,3,(-13,27),(10,30))
    elif motif=='snow':
        for a in range(0,360,60):
            line(trim,2,(0,30),(math.cos(math.radians(a))*16,30+math.sin(math.radians(a))*11))
    elif motif=='gear':
        for a in range(0,360,45):
            line(trim,5,(0,29),(math.cos(math.radians(a))*13,29+math.sin(math.radians(a))*13))
    elif motif=='rainbow':
        for j,c in enumerate(('#ff79af','#ffe370','#76ffdb','#aa96ff')):
            line(c,3,(-16+j*4,24),(0,34-j*2),(16-j*4,24))
    else:line(trim,4,(-13,27),(0,31),(13,27))
    if motif in ('pearl','flower','petals','lamp','gear','ember'):
        if motif in ('flower','petals'):
            for j in range(6):dot(trim,8*math.cos(j*math.pi/3),29+8*math.sin(j*math.pi/3),5)
        ring(0,29,8);dot(edge,0,29,4)
    else:
        gem(ink,0,29,9);gem(trim,0,29,7);gem(body,0,29,4)
    return s
