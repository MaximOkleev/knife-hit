import pygame as p
import math, random, json
from pathlib import Path

p.init()
W,H=480,760
screen=p.display.set_mode((W,H))
p.display.set_caption('Knife Hit')
clock=p.time.Clock()
fonts={n:p.font.SysFont('arial',n,bold=True) for n in (16,20,26,38,64)}
C=p.Vector2(240,270)
R=100
save=Path(__file__).with_name('record.json')
try: best=int(json.loads(save.read_text())['best'])
except (OSError,ValueError,KeyError,TypeError): best=0
bg=p.Surface((W,H))
for y in range(H):
    t=y/H
    p.draw.line(bg,(int(35-17*t),int(23-8*t),int(65-30*t)),(0,y),(W,y))

def text(s,n,x,y,color=(255,245,240)):
    a=fonts[n].render(str(s),True,color)
    screen.blit(a,a.get_rect(center=(x,y)))

def button(s,y):
    r=p.Rect(100,y-27,280,54)
    p.draw.rect(screen,(117,65,194),r.move(0,5),border_radius=18)
    p.draw.rect(screen,(164,98,240),r,border_radius=18)
    text(s,26,240,y)
    return r

import collection as art
progress=save.with_name('collection.json')
groups=(range(6),range(6,10),range(10,14))
def available(i):
    return art.styles[i][1] <= (total if i>=10 else cleared)

try:
    data=json.loads(progress.read_text())
    cleared=max(0,int(data['cleared']))
    total=max(0,int(data.get('apples',0)))
    selected=int(data['selected'])
    if not 0<=selected<len(art.styles) or not available(selected):
        selected=0
except (OSError,ValueError,TypeError,KeyError):
    cleared=selected=total=0

def persist():
    tmp=progress.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(cleared=cleared,selected=selected,apples=total)))
    tmp.replace(progress)

def reward(level=None):
    global cleared,selected,total
    if level is None:
        total+=1
        pool=groups[2]
        value=total
    else:
        if level<=cleared: return None
        cleared=value=level
        pool=range(10)
    prize=next((i for i in pool if art.styles[i][1]==value),None)
    if prize is not None: selected=prize
    persist()
    return prize

def knife(pos,a):
    center=pos+p.Vector2(math.cos(a),math.sin(a))*24
    art.draw(screen,selected,center,90-math.degrees(a))

cards=[p.Rect(25+i%2*220,105+i//2*175,210,165) for i in range(6)]
open_box=p.Rect(100,674,280,52)
tabs=[p.Rect(15+151*i,91,147,40) for i in range(3)]
def slots():
    for j,i in enumerate(groups[page]):
        yield i,cards[j].move(0,40 if page==0 else 78+45*(j//2))

def gallery():
    screen.blit(bg,(0,0))
    text('КОЛЛЕКЦИЯ',38,240,31)
    text(f'Открыто {sum(map(available,range(len(art.styles))))}/14     Уровни: {cleared}     Яблоки: {total}',16,240,67)
    for j,r in enumerate(tabs):
        p.draw.rect(screen,(134,76,210) if j==page else (56,38,86),r,border_radius=13)
        text(('Основные','Уровни','Яблоки')[j],20,*r.center)
    for i,r in slots():
        name,goal,accent,*_=art.styles[i]
        active=i==selected
        color=p.Color(accent)
        p.draw.rect(screen,(58,40,90) if active else (42,31,68),r,border_radius=18)
        if active or r.collidepoint(p.mouse.get_pos()):
            p.draw.rect(screen,color,r,2,border_radius=18)
        x,y=r.centerx,r.top
        for radius in (49,39,29):
            p.draw.circle(screen,(78,56,110),(x,y+56),radius,1)
        art.draw(screen,i,(x,y+56),-55,1.43)
        text(name,20,x,y+118,color)
        status='Выбран' if active else 'Выбрать' if available(i) else (
            f'Яблоки: {total} / {goal}' if page==2 else f'Пройди уровень {goal}')
        text(status,16,x,y+143,(255,231,165) if active else (202,185,225))
    if page:
        text('Яблоки копятся между играми' if page==2 else 'Пройди указанный уровень за одну игру',16,240,611)
    button('НАЗАД',700)

def apple(pos):
    x,y=pos
    p.draw.circle(screen,(180,35,65),(x-5,y),10)
    p.draw.circle(screen,(239,63,83),(x+5,y),10)
    p.draw.circle(screen,(255,145,145),(x-7,y-4),3)
    p.draw.line(screen,(95,55,34),(x,y-6),(x+2,y-15),3)
    p.draw.ellipse(screen,(91,207,104),(x+1,y-17,12,6))

def log(center,angle):
    p.draw.circle(screen,(15,10,28),center+(p.Vector2(0,9)),R+5)
    p.draw.circle(screen,(87,42,29),center,R+4)
    p.draw.circle(screen,(157,80,43),center,R)
    for i in range(32):
        a=angle+i*math.tau/32
        u=p.Vector2(math.cos(a),math.sin(a))
        p.draw.line(screen,(105,48,31),center+u*87,center+u*99,4)
    p.draw.circle(screen,(232,164,92),center,87)
    for r in (19,36,53,70,83): p.draw.circle(screen,(193,117,63),center,r,2)
    for i in range(5):
        a=angle+i*math.tau/5+.3
        u=p.Vector2(math.cos(a),math.sin(a))
        p.draw.line(screen,(175,99,53),center+u*64,center+u*85,2)
    p.draw.circle(screen,(179,104,57),center,7)

particles=[]
def burst(pos,col,n):
    for _ in range(n):
        a=random.uniform(0,math.tau); speed=random.uniform(40,290)
        particles.append([p.Vector2(pos),p.Vector2(math.cos(a),math.sin(a))*speed,random.uniform(.25,.8),random.randint(2,7),col])

def stage_setup():
    global stuck, apples, remaining, angle, flight, shake, transition, elapsed
    stuck=[math.pi*1.5+i*.35 for i in range(min(stage-1,4))]
    # Leave room for the widest knife and the apple's leaf.
    apples=[]
    while len(apples)<2:
        candidate=random.random()*math.tau
        if all(distance(candidate,a)>=.40 for a in stuck+apples):
            apples.append(candidate)
    remaining=min(5+stage,10); angle=0.; flight=None; shake=0.; transition=0.; elapsed=0.

def start():
    global stage,score,collected,state,fall,notice,timer
    notice=None;timer=0
    stage=1;score=0;collected=0;state='play';fall=0.;particles.clear();stage_setup()

def distance(a,b): return abs((a-b+math.pi)%math.tau-math.pi)

def record():
    global best
    if score>best:
        best=score
        try: save.write_text(json.dumps({'best':best}))
        except OSError: pass

start();state='menu'
running=True
while running:
    dt=min(clock.tick(60)/1000,.035)
    for e in p.event.get():
        if e.type==p.QUIT: running=False
        if e.type==p.KEYDOWN and e.key==p.K_ESCAPE:
            if state=='gallery': state=previous
            elif state=='play': state='pause'
            elif state=='pause': state='play'
            else: state='menu'
        if e.type==p.KEYDOWN and e.key==p.K_p:
            if state=='play': state='pause'
            elif state=='pause': state='play'
        click=e.type==p.MOUSEBUTTONDOWN and e.button==1
        space=e.type==p.KEYDOWN and e.key in (p.K_SPACE,p.K_RETURN)
        if click or space:
            if state=='gallery':
                if space or open_box.collidepoint(e.pos): state=previous
                else:
                    for j,r in enumerate(tabs):
                        if r.collidepoint(e.pos): page=j
                    for i,r in slots():
                        if r.collidepoint(e.pos) and available(i):
                            selected=i
                            persist()
            elif state in ('menu','over','pause') and click and open_box.collidepoint(e.pos):
                previous=state
                page=next(j for j,g in enumerate(groups) if selected in g)
                state='gallery'
            elif state in ('menu','over'):
                if space or p.Rect(100,553,280,54).collidepoint(e.pos): start()
            elif state=='pause':
                if space or p.Rect(100,553,280,54).collidepoint(e.pos): state='play'
            elif state=='play' and flight is None and transition<=0: flight=620.
    if state=='play':
        elapsed+=dt
        timer=max(0,timer-dt)
        speed=1.25+.22*min(stage,8)+1.55*(1-math.exp(-max(0,stage-8)/42))
        direction=1 if stage%2 else -1
        if stage>=3: direction*=1 if math.sin(elapsed*.8)>-.45 else -1
        angle=(angle+dt*speed*direction*(1+.25*math.sin(elapsed*2)))%math.tau
        shake=max(0,shake-dt*35)
        if transition>0:
            transition-=dt
            if transition<=0: stage+=1;stage_setup()
        elif flight is not None:
            flight-=dt*1500
            if flight<=C.y+R:
                hit=(math.pi/2-angle)%math.tau
                if any(distance(hit,k)<.21 for k in stuck):
                    state='over';fall=0.;burst(C+p.Vector2(0,R),(240,230,220),20);record()
                else:
                    stuck.append(hit);remaining-=1;score+=1;shake=7
                    burst(C+p.Vector2(0,R),(225,161,88),14)
                    for a in apples[:]:
                        if distance(hit,a)<.24:
                            prize=reward()
                            if prize is not None: notice=prize;timer=2.5
                            apples.remove(a);collected+=1;score+=5;burst(C+p.Vector2(0,R+10),(246,65,90),20)
                    record()
                    if remaining==0:
                        unlocked=reward(stage)
                        transition=2.1 if unlocked else .7;burst(C,(222,145,78),65)
                flight=None
    elif state=='over': fall+=dt
    elif state=='menu': angle+=dt*.7
    if state!='pause':
        for q in particles[:]:
            q[0]+=q[1]*dt;q[1].y+=420*dt;q[2]-=dt
            if q[2]<=0: particles.remove(q)
    screen.blit(bg,(0,0))
    for i in range(8):
        x=30+i*65;p.draw.line(screen,(42,29,70),(240,270),(x-30,760),2)
    center=C+p.Vector2(random.uniform(-shake,shake),random.uniform(-shake,shake))
    if transition<=0:
        for k in stuck:
            a=k+angle;knife(center+p.Vector2(math.cos(a),math.sin(a))*R,a)
        log(center,angle)
        for k in apples:
            a=k+angle;apple(center+p.Vector2(math.cos(a),math.sin(a))*(R+12))
    elif unlocked:
        text('НОВЫЙ НОЖ',38,240,195,(255,211,101))
        prize=unlocked
        art.draw(screen,prize,(240,325),-40,2.4)
        text(art.styles[prize][0],26,240,455)
        text('Уже выбран' if prize==selected else 'Добавлен в коллекцию',16,240,490)
    else: text('STAGE CLEAR!',38,240,270,(255,211,101))
    for pos,vel,life,r,col in particles: p.draw.circle(screen,col,pos,max(1,int(r*min(1,life*3))))
    if state=='play':
        if transition<=0: knife(p.Vector2(240,flight if flight is not None else 620),math.pi/2)
        text('STAGE '+str(stage),26,240,42)
        text(score,64,240,104)
        text('BEST '+str(best),16,75,45,(188,172,211))
        apple((394,45));text(total,20,430,45)
        if timer>0:
            text("Открыт нож «"+art.styles[notice][0]+"»",20,240,545,p.Color(art.styles[notice][2]))
        for i in range(remaining): p.draw.rect(screen,(255,207,100),(25,680-i*19,7,13),border_radius=3)
        text('CLICK / SPACE TO THROW',16,240,728,(190,173,216))
    elif state=='over':
        if fall<.7: knife(p.Vector2(240+fall*180,370+fall*fall*850),math.pi/2+fall*8)
    if state!='play':
        overlay=p.Surface((W,H),p.SRCALPHA);overlay.fill((16,9,35,155));screen.blit(overlay,(0,0))
        if state=='menu':
            text('KNIFE HIT',64,240,125);text('TIMING IS EVERYTHING',16,240,176,(255,208,110));button('PLAY',580);text('BEST: '+str(best),20,240,640)
        elif state=='over':
            text('GAME OVER',38,240,140);text('SCORE',20,240,410);text(score,64,240,466);button('TRY AGAIN',580);text('BEST: '+str(best),20,240,640)
        else: text('PAUSED',64,240,140);button('RESUME',580)
        if state=='gallery': gallery()
        else:
            p.draw.rect(screen,(69,46,109),open_box,border_radius=16)
            art.draw(screen,selected,(130,700),-35,.52)
            text('КОЛЛЕКЦИЯ',20,250,700)
            if state=='menu':
                art.draw(screen,selected,(240,330),-30,2.8)
                text(art.styles[selected][0],26,240,499,p.Color(art.styles[selected][2]))
    p.display.flip()
p.quit()

