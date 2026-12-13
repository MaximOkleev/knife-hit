"""Shop ledger. Lifetime pickups and bonuses are never spent directly."""
from datetime import date
from functools import lru_cache
import math
import pygame as p
import collection as art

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
DAILY=p.Rect(25,92,430,51)
CARDS=[p.Rect(21+i%2*222,158+i//2*155,214,145) for i in range(6)]

class Wallet:
    def __init__(self,data):
        self.owned=set(data.get('owned',[]))
        self.active=list(data.get('active',[-1]*3))
        self.day=data.get('day','')
        self.credit=data.get('credit',0)
        self.paid=set(data.get('paid',[]))
        self.message=''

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

    def click(self,pos,total):
        if DAILY.collidepoint(pos):
            today=date.today().isoformat()
            if self.day>=today: return False
            self.day=today
            self.credit+=10
            self.message='Получено 10 яблок'
            return True
        for i,r in enumerate(CARDS):
            if r.collidepoint(pos):
                if i not in self.owned:
                    if not self.spend(total,ITEMS[i][2]): return False
                    self.owned.add(i)
                slot=i//2
                self.active[slot]=-1 if self.active[slot]==i else i
                self.message='Снято' if self.active[slot]<0 else 'Выбрано: '+ITEMS[i][1]
                return True
        return False

    def draw(self,s,text,apple,total):
        text('МАГАЗИН',38,240,32)
        apple((185,70));text(f'Баланс: {total+self.credit}',16,262,70,'#ffe9a1')
        ready=self.day<date.today().isoformat()
        p.draw.rect(s,'#874adc' if ready else '#43305f',DAILY,border_radius=16)
        text('Забрать подарок дня  •  +10 яблок' if ready else 'Подарок дня получен',20,240,116)
        for i,r in enumerate(CARDS):
            kind,name,price,c=ITEMS[i]
            x,y=r.centerx,r.top
            active=i in self.active
            p.draw.rect(s,'#39275a',r,border_radius=18)
            if active or r.collidepoint(p.mouse.get_pos()):
                p.draw.rect(s,c,r,2,border_radius=18)
            if i<2: art.draw(s,21+i,(x,y+43),-60,1.15)
            elif i<4: s.blit(preview(i),(x-84,y+10))
            else: trail(s,x+49,y+20,i,True)
            text(kind+' • '+name,16,x,y+92,c)
            if i in self.owned:
                text('Снять' if active else 'Выбрать',16,x,y+121)
            else:
                apple((x-46,y+121));text('Купить '+str(price),16,x+16,y+121)
        text(self.message or 'Покупка сразу включит выбранный предмет',16,240,638,'#ffdda0')

@lru_cache(None)
def scene(i):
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
    for j in range(16):
        t=p.time.get_ticks()*.012+j*.7
        a,b=j*7,math.sin(t)*j*.55
        q=(x-a,y+a*.4+b) if side else (x+b,y+a)
        p.draw.circle(s,ITEMS[i][3] if j%3 else '#fff4db',q,max(1,6-j//3))
