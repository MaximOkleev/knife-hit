"""Cosmetic collection. Each sprite uses the same anchor and scale."""
import pygame as p
from functools import lru_cache

styles = [
    ('Рассвет', 0, '#ffbe50', '#a94632', '#e3f6ff', '#5791ba'),
    ('Ледяная звезда', 1, '#81faff', '#275db3', '#ceffff', '#21b5fc'),
    ('Феникс', 3, '#ffcc52', '#bc2647', '#fff486', '#ff512b'),
    ('Лунная тень', 5, '#d7afff', '#583390', '#f7dfff', '#9856ed'),
    ('Лесной дух', 8, '#b8ff88', '#126457', '#cbffcb', '#16ca94'),
    ('Затмение', 12, '#ffdc80', '#58226f', '#ed88ff', '#48238c'),
]
ink = '#140e2d'

@lru_cache(None)
def sprite(i):
    _, _, gold, grip, light, shade = styles[i]
    s = p.Surface((192,400),p.SRCALPHA)
    def pt(x,y): return (96+x*4,104+y*4)
    def shape(c,*points):
        p.draw.polygon(s,c,[pt(x,y) for x,y in points])
    def orb(c,x,y,r): p.draw.circle(s,c,pt(x,y),r*4)
    def gem(x,y,r,c):
        shape(c,(x,y-r),(x+r,y),(x,y+r),(x-r,y))
        shape('white',(x,y-r),(x,y),(x-r,y))
    if i in SERIES_INFO:
        world,rank=SERIES_INFO[i]
        catalog.paint(i,RARITY[i],s,shape,orb,gem,styles[i])
        for d in (-1,1):
            if world==0:
                orb(light,d*13,23,5);orb(shade,d*14,22,4)
            elif world==1:
                shape(light,(d*7,28),(d*12,13),(d*18,9),(d*16,22))
            elif world==2:
                for h in range(3):orb(gold,d*(9+4*h),24+h*3,3)
            elif world==3:
                shape(gold,(d*5,31),(d*12,9),(d*14,22),(d*21,14),(d*16,27))
            elif world==4:
                for h in range(3):orb(light,d*(9+4*h),22+(h%2)*5,4)
            else:
                gem(d*14,15,5,light);gem(d*18,25,4,gold)
            if rank==4:
                for y in (41,52,63):gem(d*10,y,3,light)
        return s
    if i>=23: return catalog.paint(i,RARITY[i],s,shape,orb,gem,styles[i])
    if i>=6: return rare(i,s,pt,shape,orb,gem)
    profiles = [
        [(0,-22),(8,-6),(8,29)],
        [(0,-22),(10,4),(6,2),(11,17),(6,14),(7,29)],
        [(0,-22),(5,-4),(11,-9),(8,10),(13,5),(10,20),(5,29)],
        [(0,-22),(10,-8),(12,4),(7,17),(6,29)],
        [(0,-22),(3,-7),(12,6),(11,16),(5,29)],
        [(0,-22),(11,-2),(7,3),(12,12),(6,25),(6,29)]
    ]
    edge = profiles[i]
    left = [(-x,y) for x,y in edge]
    if i == 3: left = [(0,-22),(2,-6),(-2,6),(-10,19),(-6,29)]
    shape(ink,*left,*reversed(edge))
    shape(light,*left,(0,29))
    shape(shade,*edge,(0,29))
    shape('white',*left,*( (x+2,y) for x,y in reversed(left[1:]) ))
    if i == 3:
        orb(gold,1,16,5)
        orb(shade,3,14,4)
    else:
        gem(0,14,4,grip)
        shape(gold,(0,0),(1,13),(-1,13))
    shape(ink,(-7,30),(7,30),(6,66),(-6,66))
    shape(grip,(-5,32),(5,32),(4,65),(-4,65))
    for y in range(37,62,7):
        shape(gold,(-5,y),(5,y+4),(5,y+6),(-5,y+2))
    if i in (1,2,4,5):
        for d in (-1,1):
            shape(shade,(0,32),(d*13,23),(d*18,12),(d*17,29),(d*7,35))
            shape(light,(d*7,31),(d*18,12),(d*13,27))
    tip = [27,21,17,36,19,14][i]
    for d in (-1,1):
        shape(ink,(0,25),(d*16,tip-2),(d*14,tip+6),(0,37))
        shape(gold,(0,27),(d*15,tip),(d*13,tip+5),(0,35))
        shape('white',(0,27),(d*15,tip),(d*11,tip+3))
    orb(ink,0,31,8)
    gem(0,31,7,gold)
    gem(0,31,4,shade)
    orb(gold,0,64,7)
    orb(grip,0,64,4)
    gem(0,64,3,light)
    return s

def draw(target,i,center,angle=0,scale=1):
    if i>=6 and scale>0.8:
        import math
        rank=(i-6)%4 if i<14 else max(0,RARITY[i]-2)
        t=p.time.get_ticks()/1000
        color=p.Color( styles[i][5] )
        if rank>=2 and scale>1:
            for j in range(1,5):
                radius=int(scale*(20+j*4+2*math.sin(t*3)))
                glow=p.Surface((2*radius,2*radius),p.SRCALPHA)
                p.draw.circle(glow,(*color[:3],16),(radius,radius),radius)
                target.blit(glow,glow.get_rect(center=center))
            if rank==3:
                for d in (-1,1):
                    rect=p.Rect(0,0,radius*2,radius*2)
                    rect.center=center
                    p.draw.arc(target,styles[i][2],rect,t*d,t*d+1.6,2)
        for j in range(rank*2):
            a=t+j*2.4
            x,y=p.Vector2(center)+p.Vector2(math.cos(a)*25,math.sin(a)*36)*scale
            r=scale*(1.4+math.sin(4*t+j))
            p.draw.line(target,styles[i][2],(x-r,y),(x+r,y))
            p.draw.line(target,"white",(x,y-r),(x,y+r))
    if i in SERIES_INFO and scale>1:
        import math
        world,rank=SERIES_INFO[i]
        for j in range(4+rank):
            a=p.time.get_ticks()*.002*(1+world/8)+j*math.tau/(4+rank)
            q=p.Vector2(center)+p.Vector2(scale*(31+rank),0).rotate_rad(a)
            col=journeys.COLORS[world*4+min(3,rank)]
            if world%2:
                p.draw.line(target,col,q-(3,0),q+(3,0),2)
                p.draw.line(target,col,q-(0,3),q+(0,3),2)
            else: p.draw.circle(target,col,q,max(2,int(scale*1.7)),1)
    img = p.transform.rotozoom(sprite(i),angle,scale/4)
    target.blit(img,img.get_rect(center=center))

styles.extend([
    ('Северный ветер', 10, '#7beaff','#164591','#f6ffff','#3783ef'),
    ('Громовержец', 20, '#fff17b','#32267e','#fffce4','#8671ff'),
    ('Солнечный лев', 50, '#ffd359','#902044','#fffbd3','#ff702b'),
    ('Сверхновая', 100, '#fff4bd','#33145f','#6fffff','#c053ff'),
    ('Роса', 15, '#c6ff8e','#175e54','#f4ffce','#22d997'),
    ('Сакура', 30, '#ffc1db','#75204d','#fff3ef','#ff5698'),
    ('Рубиновая роза', 40, '#ffce77','#680c41','#fff0ad','#fa204f'),
    ('Древо жизни', 100, '#ffdf76','#125656','#eaffc6','#00efb0'),
])

def rare(i,s,pt,shape,orb,gem):
    _,_,metal,hilt,ice,fire=styles[i]
    rank=(i-6)%4 if i<14 else max(0,RARITY[i]-2)
    garden=10<=i<14 or i in (14,16,18)
    def mirror(d,c,*pts):
        shape(c,*[(d*x,y) for x,y in pts])
    for d in (-1,1):
        m=lambda c,*pts: mirror(d,c,*pts)
        if garden:
            edge=[(0,-23),(4,-11),(10,0),(11,11),(6,26),(0,31)]
            if rank==1: edge=[(0,-23),(9,-9),(6,-3),(12,6),(5,26),(0,31)]
            if rank==2: edge=[(0,-23),(9,-6),(5,-1),(12,3),(7,19),(0,31)]
            if rank==3: edge=[(0,-23),(6,-9),(4,1),(13,-5),(10,13),(0,31)]
        else:
            edge=[(0,-23),(8,-4),(6,23),(0,31)]
            if rank==1: edge=[(0,-23),(10,-1),(5,-3),(11,15),(0,31)]
            if rank==2: edge=[(0,-23),(6,-4),(12,-9),(9,14),(0,31)]
            if rank==3: edge=[(0,-23),(8,-8),(5,-2),(11,6),(4,23),(0,31)]
        m(ice if d<0 else fire,*edge)
        m(fire if d<0 else hilt,(0,-16),(5,7),(0,28))
        m(metal,(0,-10),(1,12),(0,25))
        if rank>=1:
            for y in (6,14):
                m(metal,(1,y),(8,y-6),(2,y+3))
        if rank>=2:
            for k in range(rank):
                x=9+k*4
                y= -3+k*6
                m(hilt,(3,29),(x,y+8),(x+3,y),(x+3,y+13),(6,32))
                m(metal,(4,28),(x+3,y),(x+1,y+13))
                if rank==3: gem(d*x,y-6,2,ice)
        for k in range(rank+1):
            x=16+k*2
            y=16+k*6
            if garden:
                m(hilt,(0,32),(x-9,y),(x,y-3),(x-1,y+7),(8,35))
                m(fire,(0,32),(x-8,y+1),(x,y-3),(x-3,y+6))
                m(ice,(0,32),(x,y-3),(x-6,y+5))
            else:
                m(metal,(0,31),(x,y-5),(x-3,y+6),(6,35))
                m(ice,(1,30),(x,y-5),(x-6,y+5))
        m(metal,(0,33),(6,34),(4,61),(0,68))
        m(hilt,(0,35),(4,36),(3,59),(0,64))
        for y in range(39,60,6): m(fire,(0,y),(4,y-3),(0,y+3))
    if i>=14:
        for d in (-1,1):
            mirror(d,metal,(4,26),(19,7+i%5*3),(17,26),(7,32))
            gem(d*14,22,4,fire)
        for y in range(7,22,6): gem(0,y,2,metal)
    gem(0,63,8,metal)
    gem(0,63,5,fire)
    orb(ink,0,30,9)
    if garden:
        import math
        for n in range(5+rank):
            a=n*math.tau/(5+rank)
            orb(fire,round(6*math.cos(a)),30+round(6*math.sin(a)),4)
    gem(0,30,8,metal)
    gem(0,30,5,fire)
    if rank==3:
        gem(0,8,5,metal)
        gem(0,8,3,fire)
    return s


styles.extend([
    ('Арбузный лёд',5,'#bcff88','#116748','#fffcb1','#ff4161'),
    ('Золотая корка',10,'#ffec72','#873510','#fffbc4','#ff9815'),
    ('Глазурь',15,'#96ffff','#a2206b','#fff5ef','#ff7bbf'),
    ('Полярная ночь',20,'#bfffff','#1f3784','#ffffff','#46dfff'),
    ('Магма',25,'#ffc237','#5c1135','#ffef66','#ff3812'),
    ('Призма',50,'#c7fcff','#4634ac','#f7feff','#4fbaff'),
    ('Горизонт',100,'#ffadfb','#220c45','#90fcff','#ab57ff'),
])
TIERS=('Обычный','Необычный','Редкий','Эпический','Легендарный','Мифический')
TINT=('#e6deef','#8ff5a9','#76caff','#d6a0ff','#ffd26e','#ff829b')
RARITY=(0,1,1,2,2,3,2,3,4,5,1,2,3,5,2,2,3,3,4,4,5)


# Store cosmetics use separate IDs and do not count toward collection milestones.
styles.extend([
    ('Солнечный луч',0,'#ffed85','#ad4528','#fffbc3','#ff881e'),
    ('Призрак',0,'#95fff4','#29204b','#ecfafb','#25dabb'),
])
RARITY+=(4,5)
import catalog

STORE_IDS=[21,22]
for name,price,hue in zip(catalog.NAMES,catalog.PRICES,catalog.HUES):
    STORE_IDS.append(len(styles))
    tier=sum(price>=n for n in (15,35,90,225,600))
    styles.append(catalog.style(name,0,hue,tier))
    RARITY+=(tier,)

MILESTONES=[]
for goal,name,hue,tier in [
    (35,'Танец ветра',164,3),(65,'Закат империи',18,4),(85,'Звездопад',224,4),
    (110,'Небесный кит',192,5),(125,'Сердце тьмы',276,5),
    (150,'Золотой век',46,5),(175,'Алая луна',353,5),(200,'Абсолют',167,5)]:
    MILESTONES.append(len(styles))
    styles.append(catalog.style(name,goal,hue,tier))
    RARITY+=(tier,)
import bosses
BOSS_IDS=list(range(14,21))
for goal,name,hue in zip(bosses.LEVELS,('Фонарь','Механика','Агава','Пепперони','Кольца','Изотоп','Разлом','Ирис','Плазма','Чешуя'),(25,210,110,4,36,77,276,184,12,339)):
    BOSS_IDS.append(len(styles))
    tier=3 if goal<50 else 4 if goal<80 else 5
    styles.append(catalog.style(name,goal,hue,tier))
    RARITY+=(tier,)

import journeys
SERIES=[]
for world,(_,hue,_,_,names) in enumerate(journeys.WORLDS):
    series=[]
    for j,name in enumerate(names.split()):
        series.append(len(styles))
        tier=(2,3,4,5,5)[j]
        styles.append(catalog.style(name,min(40,10*(j+1)),hue+6*j,tier))
        RARITY+=(tier,)
    SERIES.append(series)
SERIES_INFO={i:(world,j) for world,ids in enumerate(SERIES) for j,i in enumerate(ids)}
