"""Shop ledger. Lifetime pickups and bonuses are never spent directly."""
from datetime import date
from functools import lru_cache
import math, random
import pygame as p
import collection as art
import catalog, scenery

BONUS=(5,15,20,30,50,35,60,100)
ITEMS=(
    ('Нож','Солнечный луч',45,'#ffd56d'),
    ('Нож','Призрак',85,'#85fff0'),
    ('Локация','Закат',25,'#ff987e'),
    ('Локация','Север',40,'#68e4ff'),
    ('След','Комета',10,'#ffc45a'),
    ('След','Аврора',20,'#b49aff'),
)
SHOP=p.Rect(100,618,280,42)
LIFE=p.Rect(72,282,336,56)
DAILY=p.Rect(15,70,208,38)
RANDOM=p.Rect(232,70,232,38)
RANGES=((5,30),(31,100),(101,300),(301,699),(700,2000))
# Round each midpoint up to the next whole apple when it ends in .5.
BANDS=tuple((lo,hi,(lo+hi+1)//2) for lo,hi in RANGES)
DRAW_ROWS=[p.Rect(15,149+95*j,450,84) for j in range(5)]
TABS=[p.Rect(18+149*j,117,144,36) for j in range(3)]
CARDS=[p.Rect(18+i%2*225,162+i//2*139,219,132) for i in range(6)]
NAV=[p.Rect(22,587,112,40),p.Rect(346,587,112,40)]
# Keep the six original item keys, even when display order changes.
ITEMS=list(ITEMS)
KNIVES={0:21,1:22}
for index,price in zip(art.STORE_IDS[2:],catalog.PRICES):
    KNIVES[len(ITEMS)]=index
    name,_,accent,*_=art.styles[index]
    ITEMS.append(('Нож',name,price,accent))
WORLDS={2:0,3:1}
for j,(name,hue) in enumerate(scenery.WORLDS):
    WORLDS[len(ITEMS)]=j+2
    ITEMS.append(('Локация',name,12+j*4,catalog.color(hue,.5,1)))
TRAILS={4:0,5:1}
for j,name in enumerate(scenery.TRAILS):
    TRAILS[len(ITEMS)]=j+2
    ITEMS.append(('След',name,25+j*10,catalog.color([192,18,280,43,210,165,10,322,135,270][j],.68,1)))
CATEGORIES=[sorted(keys,key=lambda i:ITEMS[i][2]) for keys in (KNIVES,WORLDS,TRAILS)]

def nav(s,text,page,count):
    for rect,label in zip(NAV,('<  Пред.','След.  >')):
        p.draw.rect(s,'#53368a',rect,border_radius=13)
        text(label,16,*rect.center)
    text(f'{page+1} / {count}',20,240,607)

class Wallet:
    def __init__(self,data):
        self.owned=set(data.get('owned',[]))
        self.active=list(data.get('active',[-1]*3))
        self.day=data.get('day','')
        self.credit=data.get('credit',0)
        self.paid=set(data.get('paid',[]))
        self.message=''
        self.confirm=None
        self.tab=self.page=0
        self.tier=self.price=-1

    def save(self):
        return dict(owned=sorted(self.owned),active=self.active,day=self.day,
                    credit=self.credit,paid=sorted(self.paid))

    def grant(self,done):
        new=done-self.paid
        self.credit+=sum(BONUS[i] for i in new)
        self.paid.update(new)
        return bool(new)

    def spend(self,total,cost):
        if total+self.credit<cost:
            self.message=f'Не хватает яблок: {cost-total-self.credit}'
            return False
        self.credit-=cost
        return True

    def pool(self,j):
        lo,hi,_=BANDS[j]
        return [k for k in CATEGORIES[0] if k not in self.owned and lo<=ITEMS[k][2]<=hi]

    def draw_random(self,j,total):
        pool=self.pool(j)
        self.confirm=None
        if not pool:
            self.message='Все ножи этой группы открыты'
            return None
        if not self.spend(total,BANDS[j][2]): return None
        key=random.choice(pool)
        self.owned.add(key)
        self.active[0]=key
        return KNIVES[key]

    def filtered(self):
        return [i for i in CATEGORIES[self.tab]
                if (self.tab!=0 or self.tier<0 or art.RARITY[KNIVES[i]]==self.tier)
                and (self.price<0 or (0 if ITEMS[i][2]<=30 else 1 if ITEMS[i][2]<=100 else 2)==self.price)]

    def count(self):
        return max(1,(len(self.filtered())+5)//6)

    def turn(self,delta):
        self.page=(self.page+delta)%self.count()
        self.message=''

    def entries(self):
        start=self.page*6
        return zip(self.filtered()[start:start+6],CARDS)

    def buy(self,i,total):
        if i not in self.owned:
            if not self.spend(total,ITEMS[i][2]): return False
            self.owned.add(i)
        slot=self.tab
        self.active[slot]=-1 if self.active[slot]==i else i
        self.message='Снято' if self.active[slot]<0 else 'Выбрано: '+ITEMS[i][1]
        return True

    def click(self,pos,total):
        from views import FILTERS
        if FILTERS[0].collidepoint(pos) and self.tab==0:
            self.tier=(self.tier+2)%7-1
            self.page=0
            return False
        if FILTERS[1].collidepoint(pos):
            self.price=(self.price+2)%4-1
            self.page=0
            return False
        for j,r in enumerate(TABS):
            if r.collidepoint(pos):
                self.tab=j
                self.page=0
                self.message=''
                return False
        for j,r in enumerate(NAV):
            if r.collidepoint(pos):
                self.turn(2*j-1)
                return False
        if DAILY.collidepoint(pos):
            today=date.today().isoformat()
            if self.day>=today: return False
            self.day=today
            self.credit+=10
            self.message='Получено 10 яблок'
            return True
        for i,r in self.entries():
            if r.collidepoint(pos):
                return self.buy(i,total)
        return False

    def draw(self,s,text,apple,total):
        text('МАГАЗИН',26,116,36)
        apple((308,37));text(f'{total+self.credit}',20,387,37,'#ffe9a1')
        ready=self.day<date.today().isoformat()
        p.draw.rect(s,'#874adc' if ready else '#43305f',DAILY,border_radius=14)
        text('Подарок +10 яблок' if ready else 'Подарок получен',16,*DAILY.center)
        p.draw.rect(s,'#883c76',RANDOM,border_radius=13)
        text('Случайный нож',16,*RANDOM.center,'#ffecac')
        for j,r in enumerate(TABS):
            p.draw.rect(s,'#965bea' if self.tab==j else '#392854',r,border_radius=12)
            text(('Ножи','Фоны','Следы')[j]+'  '+str(len(CATEGORIES[j])),16,*r.center)
        nav(s,text,self.page,self.count())
        for i,r in self.entries():
            kind,name,price,c=ITEMS[i]
            x,y=r.centerx,r.top
            active=i in self.active
            p.draw.rect(s,'#39275a',r,border_radius=18)
            if active or r.collidepoint(p.mouse.get_pos()):
                p.draw.rect(s,c,r,2,border_radius=18)
            if i in KNIVES: art.draw(s,KNIVES[i],(x,y+37),-64,1.11)
            elif i in WORLDS: s.blit(preview(i),(x-84,y+6))
            else: trail(s,x+49,y+20,i,True)
            text(name,16,x,y+83,'#fff6f0')
            if i in self.owned:
                text('Снять' if active else 'Выбрать',16,x,y+111)
            else:
                apple((x-46,y+111));text('Купить '+str(price),16,x+16,y+111)
        from views import FILTERS
        if not self.filtered(): text('Нет предметов с такими фильтрами',20,240,370)
        for j,r in enumerate(FILTERS):
            p.draw.rect(s,'#573579',r,border_radius=10)
            label=('Все редкости' if self.tier<0 else art.TIERS[self.tier]) if self.tab==0 else 'Все предметы'
            if j: label=('До 30','31–100','Свыше 100','Все цены')[self.price]
            text(label,16,*r.center,'#ffdda0')

@lru_cache(maxsize=3)
def scene(i):
    if i>=6: return scenery.landscape(WORLDS[i]-2)
    s=p.Surface((480,760))
    warm=i==2
    colors=('#482164','#ff975c') if warm else ('#0b164c','#3bdccc')
    for y in range(760):
        p.draw.line(s,p.Color(colors[0]).lerp(colors[1],y/780),(0,y),(480,y))
    p.draw.circle(s,'#fff4ad' if warm else '#afffff',(390,190),57)
    for n in range(55): p.draw.circle(s,'#ffe7ce',((n*137)%480,(n*31)%340),1)
    for j,c in enumerate(('#543467','#362352','#1c153c') if warm else ('#32628c','#193961','#101535')):
        pts=[(x,390+j*90+int(74*math.sin(x*.024+j*5)+29*math.cos(x*.054))) for x in range(0,501,25)]
        p.draw.polygon(s,c,pts+[(480,760),(0,760)])
    return s

@lru_cache(None)
def preview(i):
    return p.transform.smoothscale(scene(i),(168,166)).subsurface((0,31,168,66))

def trail(s,x,y,i,side=False):
    scenery.streak(s,x,y,TRAILS[i],ITEMS[i][3],side)
