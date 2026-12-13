"""Procedural targets, fragments and short impact noises."""
import math
import random
from array import array
from functools import lru_cache

import pygame as p

NAMES = ('Арбуз','Сыр','Пончик','Лёд','Лава','Алмаз','Чёрная дыра')
LEVELS = (5,10,15,20,25,50,100)
COLORS = ('#ff4864','#ffcb44','#ff80af','#75eaff','#ff5929','#76acff','#bd78ff')
import bosses, journeys
NAMES+=bosses.NAMES
LEVELS+=bosses.LEVELS
COLORS+=bosses.COLORS+journeys.COLORS
NAMES+=journeys.NAMES
volume=.8
V = p.Vector2

def boss(level):
    if level % 5:
        return None
    if level in LEVELS:
        return LEVELS.index(level)
    pool=[i for i,n in enumerate(LEVELS) if n<level]
    return pool[(level//5-1)%len(pool)]

def motion(b,t,left,flying=False):
    if b>=7: return bosses.speed(b,t,left,flying)
    if b == 0: return 2.3 + .45*math.sin(3*t)
    if b == 1: return -2.6 + 1.65*math.cos(3*t)
    if b == 2: return min(4.5,1.4+t*.38)
    if b == 3: return 3.15 if int(t/1.75)%2 else -3.15
    if b == 4: return 3.1 + 1.35*math.sin(4*t)
    if b == 5: return 2.7 if left>6 else -3.6 if left>3 else 4.5
    return 4.9*math.sin(t*1.7)+.7*math.cos(t*4)

@lru_cache(None)
def disc(b):
    s=p.Surface((212,212),p.SRCALPHA)
    c=V(106,106)
    rng=random.Random(b if b is not None else -1)
    def ring(r,col,w=0): p.draw.circle(s,col,c,r,w)
    def point(r,a): return c+V(r,0).rotate(a)
    def dot(r,a,size,col): p.draw.circle(s,col,point(r,a),size)
    ring(105,'#190e2d')
    if b is not None and b>=journeys.BASE:
        journeys.emblem(s,*divmod(b-journeys.BASE,4))
        return s
    if b is not None and b>=7:
        bosses.draw(s,b)
        return s
    if b is None:
        for r,col in [(102,'#753522'),(95,'#ad5835'),(87,'#ffcf89'),(82,'#eaa05d')]: ring(r,col)
        for j in range(38):
            a=j*360/38
            p.draw.line(s,'#542735',point(89,a),point(101,a+3),3)
        for r in range(13,83,12):
            pts=[point(r+3*math.sin(a*.05+r),a) for a in range(0,360,4)]
            p.draw.lines(s,'#c07646',True,pts,2)
        for a in (21,145,250):
            p.draw.lines(s,'#944331',False,[point(86,a),point(70,a+4),point(65,a),point(49,a+6)],3)
        dot(14,32,8,'#a35734')
    elif b==0:
        ring(102,'#187763');ring(95,'#adf586');ring(86,'#fff1c1');ring(81,COLORS[b])
        for r,n in [(35,7),(63,12)]:
            for j in range(n):
                a=j*360/n
                dot(r,a,5,'#401837');dot(r-2,a,2,'#ffb7a3')
    elif b==1:
        ring(102,'#df7915');ring(96,COLORS[b])
        for r,a,z in [(0,0,18),(43,30,12),(65,95,20),(70,165,11),(56,220,17),(72,290,13),(80,335,8)]:
            dot(r,a,z+3,'#fff187');dot(r,a,z,'#d77b1a');dot(r+4,a,z-5,'#ee9621')
    elif b==2:
        ring(102,'#a44332');ring(96,'#ffb465')
        p.draw.polygon(s,COLORS[b],[point(85+6*math.sin(a*.2),a) for a in range(360)])
        for j in range(55):
            q=point(rng.randrange(40,81),rng.randrange(360))
            p.draw.line(s,rng.choice(['#fff9cf','#66ffff','#a03070']),q,q+V(8,0).rotate(j*79),4)
        ring(36,'#ffca85');ring(29,'#7c3e45');ring(24,'#21163b')
    elif b in (3,5):
        ring(101,'#274290')
        for a in range(0,360,30):
            q,v,w=point(100,a),point(100,a+30),point(54,a+15)
            p.draw.polygon(s,rng.choice(['#428dea','#aaeaff','#5474dc'] if b==5 else ['#67dbfa','#acffff','#339acb']),[q,v,w])
            p.draw.polygon(s,COLORS[b],[q,w,c])
            p.draw.lines(s,'white',False,[q,w,c if b==3 else v],2)
        if b==5:
            p.draw.polygon(s,'#eefaff',[point(47,a) for a in range(0,360,60)])
            p.draw.polygon(s,'#77caff',[point(32,a) for a in (0,120,240)])
    elif b==4:
        ring(102,'#e93919');ring(97,'#452034')
        for a in range(0,360,40):
            pts=[point(r,a+rng.randrange(-13,14)) for r in (0,32,50,73,98)]
            for w,col in [(9,'#bb2912'),(5,'#ff6717'),(2,'#ffe075')]: p.draw.lines(s,col,False,pts,w)
    else:
        ring(102,'#6135ce');ring(97,'#251346')
        for j in range(80): dot(rng.randrange(50,96),rng.randrange(360),1,'white')
        for j in range(9):
            p.draw.lines(s,rng.choice(['#ffaae2','#a670ff','#84daff']),False,
                         [point(93-k*.76,40*j+k*2) for k in range(68)],3)
        ring(48,'#ff8bdf');ring(43,'#fff7da');ring(39,'#070419')
    return s

def target(screen,center,b,angle,t):
    img=p.transform.rotate(disc(b),-math.degrees(angle))
    screen.blit(img,img.get_rect(center=center))
    bosses.overlay(screen,center,b,angle,t)
    if b in (4,6):
        p.draw.circle(screen,'#ffcd79' if b==4 else '#ffd6ff',center,101,2+round(1.5*math.sin(t*4)))

def scatter(b,angle):
    pieces=[]
    for a in range(0,360,45):
        mask=p.Surface((212,212),p.SRCALPHA)
        c=V(106,106)
        p.draw.polygon(mask,'white',[c,c+V(160,0).rotate(a),c+V(160,0).rotate(a+45)])
        mask.blit(disc(b),(0,0),special_flags=p.BLEND_RGBA_MULT)
        pieces.append((mask,V(330,0).rotate(a+22.5+math.degrees(angle))))
    return pieces

def debris(screen,pieces,t,angle):
    for image,v in pieces:
        img=p.transform.rotate(image,-math.degrees(angle)+v.x*t*.5)
        img.set_alpha(max(0,int(255*(1-t/.68))))
        screen.blit(img,img.get_rect(center=V(240,270)+v*t+V(0,550*t*t)))

@lru_cache(None)
def noise(kind):
    rate,fmt,channels=p.mixer.get_init()
    if fmt!=-16: return None
    rng=random.Random(kind)
    duration,decay,smooth={'hit':(.13,33,.88),'break':(.46,6,.71),
        'apple':(.09,50,.13),'fail':(.28,14,.32),'reward':(.42,7,.08)}[kind]
    samples=array('h')
    y=last=0
    for i in range(int(rate*duration)):
        x=rng.uniform(-1,1)
        y=smooth*y+(1-smooth)*x
        t=i/rate
        val=y-last if kind in ('reward','apple') else y
        last=y
        amp=math.exp(-t*decay)
        if kind in ('break','reward'): amp*=rng.random() if i%230<90 else .14
        samples.extend([int(12500*val*amp)]*channels)
    return p.mixer.Sound(buffer=samples)

def sound(kind,enabled):
    if enabled and p.mixer.get_init():
        clip=noise(kind)
        if clip:
            clip.set_volume(volume)
            clip.play()
