"""Lifetime milestones and their progress screen."""
import math
import pygame as p
from shop import BONUS

GOALS = (
    ('Первый шаг', 'Пройди первый уровень', 1),
    ('Снайпер', 'Собери яблоки тремя бросками подряд', 3),
    ('Молния', 'Пройди уровень за 3 секунды или быстрее', 1),
    ('Охотник', 'Победи боссов 10 раз', 10),
    ('Семь корон', 'Победи всех разных боссов', 7),
    ('Коллекционер', 'Открой 20 ножей', 20),
    ('Марафон', 'Пройди 50 уровней за одну игру', 50),
    ('Яблочный сад', 'Собери 1000 яблок', 1000),
)

class Medals:
    def __init__(self,data):
        self.stats={k:max(0,int(data.get(k,0))) for k in ('chain','fast','bosses')}
        self.streak=0
        self.completed=set()
        self.pending=[]
        self.time=0

    def hit(self,apple):
        self.streak=self.streak+1 if apple else 0
        self.stats['chain']=max(self.stats['chain'],self.streak)

    def finish(self,seconds,boss):
        if seconds<=3: self.stats['fast']=1
        if boss is not None: self.stats['bosses']+=1

    def sync(self,level,apples,wins,knives,initial=False):
        self.stats['bosses']=max(wins,self.stats['bosses'])
        self.values=(level,self.stats['chain'],self.stats['fast'],
                     self.stats['bosses'],wins,knives,level,apples)
        done={i for i,(_,_,n) in enumerate(GOALS) if self.values[i]>=n}
        if not initial: self.pending.extend(sorted(done-self.completed))
        self.completed=done

    def draw(self,screen,text,apple):
        text('ДОСТИЖЕНИЯ',38,240,35)
        text(f'{len(self.completed)} / 8   •   Награды зачисляются автоматически',16,240,74,'#ffce87')
        for i,(name,desc,goal) in enumerate(GOALS):
            y=96+70*i
            done=i in self.completed
            color='#ffce6b' if done else '#bda2f6'
            rect=p.Rect(14,y,452,65)
            p.draw.rect(screen,'#130d27',rect.move(0,3),border_radius=16)
            p.draw.rect(screen,'#48305e' if done else '#30214e',rect,border_radius=16)
            p.draw.rect(screen,'#986344' if done else '#54377a',rect,1,border_radius=16)
            badge(screen,i,49,y+32,done)
            text(name,16,154,y+17,color)
            current=min(self.values[i],goal)
            text('Готово' if done else f'{current}/{goal}',16,303,y+17,color)
            apple((387,y+19))
            text('+'+str(BONUS[i]),16,430,y+17,'#ffe394')
            text(desc,16,265,y+39)
            p.draw.rect(screen,'#19132b',(84,y+55,360,5),border_radius=2)
            if current: p.draw.rect(screen,color,(84,y+55,max(2,round(360*current/goal)),5),border_radius=2)

    def notify(self,screen,text,dt):
        if not self.pending: return
        self.time+=dt
        p.draw.rect(screen,'#422a60',(49,701,382,50),border_radius=15)
        p.draw.rect(screen,'#efbd76',(49,701,382,50),2,border_radius=15)
        i=self.pending[0]
        badge(screen,i,85,725,True)
        text(GOALS[i][0]+'   +'+str(BONUS[i])+' яблок',16,262,726,'#ffe091')
        if self.time>=2.2:
            self.time=0
            self.pending.pop(0)


def badge(s,i,x,y,done):
    gold='#ffd266' if done else '#9172b9'
    c=('#9feeee','#ff93ac','#ffd84d','#fa876d','#ffcb5c','#89defe','#a6ffbf','#ff6481')[i]
    def poly(points,col):
        p.draw.polygon(s,col,[(x+a,y+b) for a,b in points])
    for d in (-1,1):
        poly([(d*4,7),(d*14,6),(d*19,28),(d*10,24),(d*4,29)],'#ec5278' if done else '#64439a')
    for radius,col in [(24,'#1a1031'),(22,gold),(19,'#67377e'),(16,'#251636')]:
        p.draw.circle(s,col,(x,y),radius)
    if i==0:
        poly([(math.sin(j*math.pi/5)*r,-math.cos(j*math.pi/5)*r) for j,r in enumerate([15,7]*5)],c)
    elif i==1:
        for r in (13,8,3): p.draw.circle(s,c,(x,y),r,3)
    elif i==2:
        poly([(2,-14),(-10,3),(-1,3),(-4,14),(11,-4),(3,-4),(8,-14)],c)
    elif i==3:
        poly([(-13,-8),(0,-13),(13,-8),(10,6),(0,14),(-10,6)],c)
        poly([(0,-10),(10,-6),(7,5),(0,10)],'#a34269')
    elif i==4:
        poly([(-14,-8),(-6,-2),(0,-12),(6,-2),(14,-8),(10,8),(-10,8)],c)
        p.draw.line(s,'white',(x-9,y+5),(x+9,y+5),2)
    elif i==5:
        poly([(-14,-4),(-7,-11),(7,-11),(14,-4),(0,13)],c)
        poly([(-6,-4),(6,-4),(0,13)],'#527edb')
    elif i==6:
        for k in (-6,3): poly([(k-5,-10),(k+5,0),(k-5,10),(k,10),(k+10,0),(k,-10)],c)
    else:
        for d in (-4,4): p.draw.circle(s,c,(x+d,y+3),8)
        poly([(0,-5),(3,-13),(12,-12),(8,-6)],'#8dff80')
    if done: p.draw.circle(s,'#fffbdd',(x-14,y-14),3)
