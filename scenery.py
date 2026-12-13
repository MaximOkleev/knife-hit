"""Shop scenery and trail previews."""
from functools import lru_cache
import random
import math
import pygame as p
from catalog import color

WORLDS=(
    ('Багряный лес',351),('Лунный порт',218),('Сакура',327),('Дюны',32),
    ('Мегаполис',264),('Глубины',196),('Вулкан',9),('Млечный путь',246),
    ('Хвойный бор',154),('Тихая бухта',181),('Сад духов',282),('Марс',13),
    ('Токио',316),('Кораллы',175),('Пепельный пик',342),('Сатурн',36),
    ('Тайга',205),('Лагуна',161),('Золотой сад',42),('Мираж',295),
    ('Кибергород',190),('Атлантида',226),('Ледяной пик',187),('Небула',302),
    ('Чаща',97),('Океан грёз',266),('Эдем',140),('Затмение',352))
TRAILS=('Иней','Угольки','Радуга','Звёзды','Молния','Пузыри','Пламя','Спираль','Вихрь','Портал')

@lru_cache(maxsize=4)
def landscape(n):
    s=p.Surface((480,760))
    h=WORLDS[n][1]
    rng=random.Random(n)
    kind=n%8
    a,b=p.Color(color(h-32,.76,.19)),p.Color(color(h,.64,.91))
    for y in range(760):
        p.draw.line(s,a.lerp(b,min(1,y/540)),(0,y),(480,y))
    for j in range(85):
        p.draw.circle(s,color(h,.2,.96),(rng.randrange(480),rng.randrange(100,480)),rng.choice([1,1,2]))
    x=65 if n//8%2 else 405
    if kind!=5:
        r=rng.randint(37,62)
        p.draw.circle(s,color(h+34,.31,1),(x,219),r)
        if n%3==1: p.draw.circle(s,color(h,.65,.34),(x+15,210),r-4)
    if kind==7:
        p.draw.ellipse(s,'#fff2e4',(x-90,205,180,28),4)
        for j in range(9):
            p.draw.circle(s,color(h+j*15,.6,.87),(rng.randrange(480),rng.randrange(330,690)),rng.randrange(5,20))
    if kind==1:
        p.draw.rect(s,color(h,.8,.42),(0,396,480,364))
        for j in range(100):
            y=rng.randrange(397,700)
            u=rng.randrange(480)
            p.draw.line(s,color(h,.45,.6),(u,y),(u+25,y))
            p.draw.line(s,'#f8caaa',(x-rng.randrange(27),y),(x+rng.randrange(27),y))
        for u in (50,135,388):
            p.draw.polygon(s,'#18112d',[(u,450),(u+36,450),(u+28,459),(u+7,459)])
            p.draw.polygon(s,'#ffe7c0',[(u+15,413),(u+15,446),(u+33,446)])
    elif kind==4:
        for j in range(2):
            for x in range(0,480,40):
                y=rng.randrange(290,460)+100*j
                p.draw.rect(s,color(h,.78,.34-.16*j),(x,y,39,760-y))
                for u in range(x+4,x+36,10):
                    for v in range(y+10,676,17):
                        if rng.random()<.35:p.draw.rect(s,color(h+65,.5,.88),(u,v,4,7))
    else:
        for j in range(3):
            col=color(h-20*j,.7,.53-.16*j)
            line=[(z,430+81*j+int(60*math.sin(z*.014+n+j))) for z in range(0,491,10)]
            p.draw.polygon(s,col,line+[(490,760),(0,760)])
            for u,y in line[::4]:
                height=rng.randrange(45,133)
                if kind==0:
                    for m in range(3):
                        v=y-height+m*23
                        p.draw.polygon(s,col,[(u,v),(u-29,v+82),(u+29,v+82)])
                if kind==2:
                    p.draw.line(s,col,(u,y),(u,y-height),7)
                    for _ in range(9):
                        p.draw.circle(s,color(h+rng.randrange(24),.53,.8-j*.2),(u+rng.randrange(-23,23),y-height+rng.randrange(-20,20)),16)
                if kind==5:
                    p.draw.circle(s,'#8de7ff',(u,y-height-125),rng.randrange(4,16),2)
                    for d in (-1,1):
                        p.draw.lines(s,col,False,[(u,y),(u+10*d,y-51),(u-10*d,y-height)],6)
                if kind==6 and u%160==0:
                    p.draw.polygon(s,col,[(u-110,y),(u,y-175),(u+110,y)])
                    p.draw.polygon(s,color(h,.39,1),[(u-32,y-123),(u,y-175),(u+32,y-123),(u+7,y-139),(u,y-128)])
    shade=p.Surface((480,760),p.SRCALPHA)
    shade.fill((12,5,39,60))
    s.blit(shade,(0,0))
    return s

def streak(s,x,y,n,c,side):
    last=None
    for j in range(20):
        t=p.time.get_ticks()*.009+j*.65
        d=j*5
        a=math.sin(t)*(4+n)
        tint=color(t*23,.65,1) if n==4 else c
        if n==6:a=(j%3-1)*7
        if n==8:tint=color(55-j*2.7,.95,1)
        for sign in ((1,-1) if n in (9,10,11) else (1,)):
            q=(x-d,y+d*.4+a*sign) if side else (x+a*sign,y+d)
            r=max(1,6-j//4)
            if n==6 and last: p.draw.line(s,tint,last,q,3)
            elif n in (2,5):
                p.draw.line(s,tint,(q[0]-r,q[1]),(q[0]+r,q[1]),2)
                p.draw.line(s,tint,(q[0],q[1]-r),(q[0],q[1]+r),2)
            else: p.draw.circle(s,tint if j%4 else 'white',q,r,1 if n in (7,11) else 0)
            last=q
