"""Lifetime milestones and their progress screen."""
import math
import pygame as p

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

    def draw(self,screen,text):
        text('ДОСТИЖЕНИЯ',38,240,38)
        text(f'Получено {len(self.completed)} из {len(GOALS)}',16,240,75,'#ffcf78')
        for i,(name,desc,goal) in enumerate(GOALS):
            y=99+70*i
            done=i in self.completed
            color='#ffce6b' if done else '#aa96e8'
            p.draw.rect(screen,'#42315d' if done else '#2c2049',(14,y,452,65),border_radius=13)
            p.draw.circle(screen,'#211635',(48,y+31),21)
            points=[(48+math.sin(j*math.pi/5)*r,y+31-math.cos(j*math.pi/5)*r)
                    for j,r in enumerate([16,7]*5)]
            p.draw.polygon(screen,color,points,0 if done else 2)
            text(name,20,167,y+16,color)
            current=min(self.values[i],goal)
            text('Готово' if done else f'{current} / {goal}',16,407,y+16,color)
            text(desc,16,260,y+39)
            p.draw.rect(screen,'#19132b',(80,y+55,365,4))
            if current: p.draw.rect(screen,color,(80,y+55,round(365*current/goal),4))

    def notify(self,screen,text,dt):
        if not self.pending: return
        self.time+=dt
        p.draw.rect(screen,'#422a60',(49,701,382,50),border_radius=15)
        p.draw.rect(screen,'#efbd76',(49,701,382,50),2,border_radius=15)
        text('Достижение  •  '+GOALS[self.pending[0]][0],20,240,726,'#ffe091')
        if self.time>=2.2:
            self.time=0
            self.pending.pop(0)
