"""Six independent, replayable campaigns. Stage numbers start at one."""
import math
from functools import lru_cache
import pygame as p
from catalog import color

WORLDS=(
    ('Бухта маяков',188,'Приливы меняют скорость','Волна Ракушка Водоворот Маяк','Бриз Перламутр Штиль Фарватер Посейдон'),
    ('Лес светляков',132,'Короткие остановки','Спора Росток Цикада Дриада','Папоротник Светлячок Эхо Ольха Лесовик'),
    ('Город часов',39,'Рывки в ритме часов','Пружина Маятник Хронометр Куранты','Латунь Анкер Минутник Календарь Хронос'),
    ('Пепельный край',12,'Разгон после попаданий','Уголёк Искровик Метеорит Кальдера','Жар Шлак Базальт Обсидиан Саламандра'),
    ('Лунный сад',304,'Развороты каждые две секунды','Бутон Орхидея Мотылёк Селена','Пыльца Астра Лепесток Лунник Цветение'),
    ('Звёздный порт',251,'Смена темпа и направления','Зонд Спутник Комета Сингулярность','Вектор Плеяды Спектр Гравитация Космос'))
NAMES=tuple(name for world in WORLDS for name in world[3].split())
COLORS=tuple(color(w[1]+j*7,.52,1) for w in WORLDS for j in range(4))
ENTRY=p.Rect(16,553,216,54)
PLAY=p.Rect(248,553,216,54)
CARDS=[p.Rect(16+228*(i%2),106+175*(i//2),220,163) for i in range(6)]
START=p.Rect(57,590,366,62)
EXIT=p.Rect(112,201,256,47)
REWARDS=[p.Rect(25,182+78*i,430,70) for i in range(5)]
GOLD='#ffdc8a'
BASE=17

def load(data):
    values=data.get('journeys',[])
    return [max(0,min(40,int(x))) for x in (values+[0]*6)[:6]]

def advance(progress,world,stage):
    if stage!=progress[world]+1 or stage>40: return []
    progress[world]=stage
    if stage%10: return []
    return [stage//10-1]+([4] if stage==40 else [])

def boss(world,stage):
    return BASE+4*world+stage//10-1 if stage%10==0 else None

def motion(world,stage,t,left):
    rank=(stage-1)//10
    v=1.48+stage*.045+(.32 if stage%10==0 else 0)
    pulse=t*(1.4+.12*rank)+stage*.61
    if world==0: value=v*(1+.5*math.sin(pulse))
    elif world==1: value=0 if (t+stage*.13)%2.35<.4 else -v
    elif world==2: value=v*(1.42 if t%.63<.36 else .32)
    elif world==3: value=-(v*.65+.19*(11-left))
    elif world==4: value=v*(1 if int(t/2)%2==0 else -.63)
    else: value=v*(1.04*math.sin(pulse)+.21*math.cos(3*t)+.47)
    if stage%10==0:
        if rank==0: value*=1+.18*math.sin(t*4)
        if rank==1: value*=1 if left>4 else -1
        if rank==2: value*=.6 if t%2<.55 else 1.18
        if rank==3: value*=1 if left>6 else -1.12 if left>3 else 1.3
    return max(-5.1,min(5.1,value))

def emblem(s,world,rank):
    c=p.Vector2(106,106)
    h=WORLDS[world][1]+rank*7
    bright=color(h,.48,1); mid=color(h,.84,.83); dark=color(h-20,.72,.28)
    def pt(r,a): return c+p.Vector2(r,0).rotate(a)
    def ring(r,col,w=0): p.draw.circle(s,col,c,r,w)
    ring(103,dark);ring(100,bright);ring(95,dark)
    for a in range(0,360,15):
        p.draw.line(s,mid,pt(84,a),pt(94,a+4),6)
    ring(80,mid);ring(75,dark)
    n=rank+3
    for j in range(n):
        a=j*360/n
        if world==0:
            p.draw.lines(s,bright,False,[pt(70-k,a+2*k) for k in range(52)],8)
        elif world==1:
            p.draw.polygon(s,mid,[c,pt(48,a-19),pt(74,a),pt(48,a+19)])
            p.draw.line(s,bright,c,pt(63,a),4)
        elif world==2:
            p.draw.line(s,bright,pt(24,a),pt(66,a),7)
            p.draw.circle(s,GOLD,pt(55,a),10)
        elif world==3:
            p.draw.polygon(s,mid,[c,pt(47,a-25),pt(75,a+15),pt(46,a+10)])
            p.draw.polygon(s,GOLD,[c,pt(42,a),pt(47,a+17)])
        elif world==4:
            p.draw.circle(s,mid,pt(40,a),27)
            p.draw.circle(s,bright,pt(40,a),22,3)
        else:
            p.draw.polygon(s,bright,[pt(72,a),pt(17,a-30),pt(34,a+12)])
            p.draw.circle(s,'white',pt(53,a+32),4)
    ring(28,dark);ring(24,bright,3)
    p.draw.polygon(s,GOLD,[pt(17,360*j/n-90) for j in range(n)])
    for j in range(rank+1):p.draw.circle(s,'white',pt(88,270+12*j-6*rank),4)

@lru_cache(None)
def background(world):
    h=WORLDS[world][1]
    s=p.Surface((480,760))
    for y in range(760):
        p.draw.line(s,color(h-15+y*.035,.65,.16+.28*math.sin(y*.004)),(0,y),(480,y))
    for i in range(80):
        p.draw.circle(s,color(h,.5,.75),((i*137)%480,(i*79)%760),1+i%2)
    for j in range(3):
        pts=[(x,575+63*j+55*math.sin(x*.013+j+world)) for x in range(0,481,8)]
        p.draw.polygon(s,color(h-10*j,.7,.27-.06*j),pts+[(480,760),(0,760)])
    return s
