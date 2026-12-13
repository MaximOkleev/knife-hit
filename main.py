import pygame as p
import math, random, json, os, sys
import effects as fx
import shop
from medals import Medals
from pathlib import Path

p.init()
W,H=480,760
screen=p.display.set_mode((W,H))
p.display.set_caption('Knife Hit')
clock=p.time.Clock()
fonts={n:p.font.SysFont('arial',n,bold=True) for n in (16,20,26,38,64)}
C=p.Vector2(240,270)
R=100
folder=Path(__file__).parent
if getattr(sys,'frozen',False):
    folder=Path(os.environ['LOCALAPPDATA'])/'KnifeHit'
    folder.mkdir(parents=True,exist_ok=True)
save=folder/'record.json'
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
data={}
progress=save.with_name('collection.json')
levels=sorted([*range(10),*art.MILESTONES],key=lambda i:art.styles[i][1])
groups=[levels,list(range(10,14)),list(range(14,21)),[]]
base_ids=levels+groups[1]+groups[2]
store_keys={v:k for k,v in shop.KNIVES.items()}
def available(i):
    if i in store_keys: return store_keys[i] in wallet.owned
    if i in groups[2]: return i in wins
    return art.styles[i][1] <= (total if i in groups[1] else cleared)

try:
    data=json.loads(progress.read_text())
    cleared=max(0,int(data['cleared']))
    total=max(0,int(data.get('apples',0)))
    wins=set(data.get('wins',[])).intersection(groups[2])
    audio=data.get('sound',True)
    selected=int(data['selected'])
    if selected not in base_ids or not available(selected):
        selected=0
except (OSError,ValueError,TypeError,KeyError):
    cleared=selected=total=0
    wins=set();audio=True

wallet=shop.Wallet(data.get('wallet',{}) if isinstance(data,dict) else {})
def equipped():
    return selected if wallet.active[0]<0 else shop.KNIVES[wallet.active[0]]

medals=Medals(data.get('medals',{}) if isinstance(data,dict) else {})
def update_medals(initial=False):
    medals.sync(cleared,total,len(wins),sum(map(available,base_ids)),initial)


def persist():
    tmp=progress.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(cleared=cleared,selected=selected,apples=total,wins=sorted(wins),sound=audio,medals=medals.stats,wallet=wallet.save())))
    tmp.replace(progress)

update_medals(True)
if wallet.grant(medals.completed): persist()

def reward(level=None):
    global cleared,selected,total
    if level is None:
        total+=1
        pool=groups[1]
        value=total
    else:
        if level<=cleared: return None
        cleared=value=level
        pool=levels
    prize=next((i for i in pool if art.styles[i][1]==value),None)
    if prize is not None:
        selected=prize;wallet.active[0]=-1
    persist()
    return prize

def knife(pos,a):
    center=pos+p.Vector2(math.cos(a),math.sin(a))*24
    art.draw(screen,equipped(),center,90-math.degrees(a))

open_box=p.Rect(100,674,280,52)
collection_box=p.Rect(16,674,218,52)
medal_box=p.Rect(246,674,218,52)
tabs=[p.Rect(12+115*i,91,110,40) for i in range(4)]
def pages():
    return max(1,(len(groups[page])+7)//8)

def slots():
    for j,i in enumerate(groups[page][offset*8:offset*8+8]):
        yield i,p.Rect(16+j%2*228,139+j//2*110,220,104)

def rarity(i,x,y):
    rank=art.RARITY[i]
    text(art.TIERS[rank],16,x,y,art.TINT[rank])

def gallery():
    screen.blit(bg,(0,0))
    text('КОЛЛЕКЦИЯ',38,240,31)
    text(f'Коллекция {sum(map(available,base_ids))}/29    Куплено {len(groups[3])}/48    Яблоки {total}',16,240,67)
    for j,r in enumerate(tabs):
        p.draw.rect(screen,(134,76,210) if j==page else (56,38,86),r,border_radius=13)
        text(('Уровни','Яблоки','Боссы','Куплено')[j],16,*r.center)
    for i,r in slots():
        name,goal,accent,*_=art.styles[i]
        active=i==equipped()
        p.draw.rect(screen,(58,40,90) if active else (42,31,68),r,border_radius=16)
        if active or r.collidepoint(p.mouse.get_pos()):
            p.draw.rect(screen,accent,r,2,border_radius=16)
        x,y=r.centerx,r.top
        art.draw(screen,i,(r.left+35,y+44),-18,.85)
        text(name,16,x+25,y+21,accent)
        rarity(i,x+25,y+47)
        status='Выбран' if active else 'Выбрать' if available(i) else (
            f'Яблоки: {total} / {goal}' if page==1 else
            f'{fx.NAMES[i-14]} • ур. {goal}' if page==2 else f'Пройди уровень {goal}')
        text(status,16,x,y+83,(255,231,165) if active else (202,185,225))
    if pages()>1: shop.nav(screen,text,offset,pages())
    if not groups[page]:
        text('Здесь появятся купленные ножи',20,240,339)
        text('Загляни в магазин в главном меню',16,240,375)
    text((f'Пройдено уровней подряд: {cleared}','Считаются только собранные яблоки','Победи босса, чтобы получить нож','Покупки можно выбирать бесплатно')[page],16,240,648)
    button('НАЗАД',700)

def apple(pos):
    x,y=pos
    p.draw.circle(screen,(180,35,65),(x-5,y),10)
    p.draw.circle(screen,(239,63,83),(x+5,y),10)
    p.draw.circle(screen,(255,145,145),(x-7,y-4),3)
    p.draw.line(screen,(95,55,34),(x,y-6),(x+2,y-15),3)
    p.draw.ellipse(screen,(91,207,104),(x+1,y-17,12,6))

particles=[]
def burst(pos,col,n):
    for _ in range(n):
        a=random.uniform(0,math.tau); speed=random.uniform(40,290)
        particles.append([p.Vector2(pos),p.Vector2(math.cos(a),math.sin(a))*speed,random.uniform(.25,.8),random.randint(2,7),col])

def stage_setup():
    global stuck, apples, remaining, angle, flight, shake, transition, elapsed
    global boss
    boss=fx.boss(stage)
    stuck=[math.pi*1.5+i*.35 for i in range(min(stage-1,4))]
    # Leave room for the widest knife and the apple's leaf.
    apples=[]
    while len(apples)<2:
        candidate=random.random()*math.tau
        if all(distance(candidate,a)>=.40 for a in stuck+apples):
            apples.append(candidate)
    remaining=min(5+stage,10); angle=0.; flight=None; shake=0.; transition=0.; elapsed=0.

def start():
    global revived,stage,score,collected,state,fall,notice,timer
    revived=False
    medals.streak=0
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
        if e.type==p.KEYDOWN and e.key==p.K_m:
            audio=not audio
            persist()
            fx.sound('hit',audio)
        if e.type==p.QUIT: running=False
        if e.type==p.KEYDOWN and e.key==p.K_ESCAPE:
            if state in ('gallery','medals','shop'): state=previous
            elif state=='play': state='pause'
            elif state=='pause': state='play'
            else: state='menu'
        if e.type==p.KEYDOWN and e.key==p.K_p:
            if state=='play': state='pause'
            elif state=='pause': state='play'
        if e.type==p.MOUSEWHEEL or (e.type==p.KEYDOWN and e.key in (p.K_LEFT,p.K_RIGHT)):
            delta=-e.y if e.type==p.MOUSEWHEEL else (1 if e.key==p.K_RIGHT else -1)
            if state=='shop': wallet.turn(delta)
            if state=='gallery': offset=(offset+delta)%pages()
        click=e.type==p.MOUSEBUTTONDOWN and e.button==1
        space=e.type==p.KEYDOWN and e.key in (p.K_SPACE,p.K_RETURN)
        if click or space:
            if state=='shop':
                if space or open_box.collidepoint(e.pos): state=previous
                elif wallet.click(e.pos,total):
                    persist()
                    fx.sound('reward',audio)
            elif state=='menu' and click and shop.SHOP.collidepoint(e.pos):
                previous=state
                wallet.message=''
                state='shop'
            elif state=='over' and not revived and click and shop.LIFE.collidepoint(e.pos):
                if wallet.spend(total,15):
                    revived=True
                    medals.streak=0
                    state='play'
                    particles.clear()
                    persist()
            elif state=='medals':
                if space or open_box.collidepoint(e.pos): state=previous
            elif state=='gallery':
                if space or open_box.collidepoint(e.pos): state=previous
                else:
                    for j,r in enumerate(tabs):
                        if r.collidepoint(e.pos): page=j;offset=0
                    for j,r in enumerate(shop.NAV):
                        if r.collidepoint(e.pos): offset=(offset+2*j-1)%pages()
                    for i,r in slots():
                        if r.collidepoint(e.pos) and available(i):
                            if i in store_keys:
                                wallet.active[0]=store_keys[i]
                            else:
                                wallet.active[0]=-1
                                selected=i
                            persist()
            elif state in ('menu','over','pause') and click and medal_box.collidepoint(e.pos):
                previous=state
                state='medals'
            elif state in ('menu','over','pause') and click and collection_box.collidepoint(e.pos):
                previous=state
                groups[3]=[shop.KNIVES[k] for k in shop.CATEGORIES[0] if k in wallet.owned]
                page=next(j for j,g in enumerate(groups) if equipped() in g)
                offset=groups[page].index(equipped())//8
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
        velocity=fx.motion(boss,elapsed,remaining) if boss is not None else speed*direction*(1+.25*math.sin(elapsed*2))
        if transition<=0: angle=(angle+dt*velocity)%math.tau
        shake=max(0,shake-dt*35)
        if transition>0:
            if unlocked and duration-transition<.6<=duration-transition+dt:
                fx.sound('reward',audio)
            transition-=dt
            if transition<=0: stage+=1;stage_setup()
        elif flight is not None:
            flight-=dt*1500
            if flight<=C.y+R:
                hit=(math.pi/2-angle)%math.tau
                if any(distance(hit,k)<.21 for k in stuck):
                    fx.sound('fail',audio);state='over';fall=0.;burst(C+p.Vector2(0,R),(240,230,220),20);record()
                else:
                    fx.sound('hit',audio)
                    stuck.append(hit);remaining-=1;score+=1;shake=7
                    burst(C+p.Vector2(0,R),(225,161,88),14)
                    medals.hit(any(distance(hit,a)<.24 for a in apples))
                    for a in apples[:]:
                        if distance(hit,a)<.24:
                            prize=reward()
                            fx.sound('reward' if prize is not None else 'apple',audio)
                            if prize is not None: notice=prize;timer=2.5
                            apples.remove(a);collected+=1;score+=5;burst(C+p.Vector2(0,R+10),(246,65,90),20)
                    record()
                    if remaining==0:
                        medals.finish(elapsed,boss)
                        unlocked=reward(stage)
                        extra=unlocked
                        if boss is not None and 14+boss not in wins:
                            wallet.active[0]=-1
                            selected=unlocked=14+boss
                            wins.add(selected)
                            persist()
                        pieces=fx.scatter(boss,angle)
                        duration=transition=2.9 if unlocked else .85
                        fx.sound('break',audio)
                        burst(C,fx.COLORS[boss] if boss is not None else (222,145,78),65)
                    update_medals()
                    if wallet.grant(medals.completed) or remaining==0: persist()
                flight=None
    elif state=='over': fall+=dt
    elif state=='menu': angle+=dt*.7
    if state!='pause':
        for q in particles[:]:
            q[0]+=q[1]*dt;q[1].y+=420*dt;q[2]-=dt
            if q[2]<=0: particles.remove(q)
    location=wallet.active[1]
    screen.blit(bg if location<0 else shop.scene(location),(0,0))
    for i in range(8 if location<0 else 0):
        x=30+i*65;p.draw.line(screen,(42,29,70),(240,270),(x-30,760),2)
    center=C+p.Vector2(random.uniform(-shake,shake),random.uniform(-shake,shake))
    if transition<=0:
        for k in stuck:
            a=k+angle;knife(center+p.Vector2(math.cos(a),math.sin(a))*R,a)
        fx.target(screen,center,boss,angle,elapsed)
        for k in apples:
            a=k+angle;apple(center+p.Vector2(math.cos(a),math.sin(a))*(R+12))
    elif duration-transition<.6:
        fx.debris(screen,pieces,duration-transition,angle)
    elif unlocked:
        text('НОВЫЙ НОЖ',38,240,195,(255,211,101))
        prize=unlocked
        art.draw(screen,prize,(240,325),-40,2.4)
        text(art.styles[prize][0],26,240,455)
        rarity(prize,240,487)
        if extra and extra!=prize: text('Также открыт: '+art.styles[extra][0],16,240,515)
    else: text('УРОВЕНЬ ПРОЙДЕН',38,240,270,(255,211,101))
    for pos,vel,life,r,col in particles: p.draw.circle(screen,col,pos,max(1,int(r*min(1,life*3))))
    if state=='play':
        if flight is not None and wallet.active[2]>=0: shop.trail(screen,240,flight+62,wallet.active[2])
        if transition<=0: knife(p.Vector2(240,flight if flight is not None else 620),math.pi/2)
        text('УРОВЕНЬ '+str(stage),20,240,42)
        if boss is not None and transition<=0:
            text('БОСС  •  '+fx.NAMES[boss].upper(),20,240,478,fx.COLORS[boss])
        text(score,26,240,74)
        text('РЕКОРД '+str(best),16,75,45,(188,172,211))
        apple((394,45));text(total+wallet.credit,20,430,45)
        if timer>0:
            text("Открыт нож «"+art.styles[notice][0]+"»",20,240,545,p.Color(art.styles[notice][2]))
        for i in range(remaining): p.draw.rect(screen,(255,207,100),(25,680-i*19,7,13),border_radius=3)
        text('БРОСОК  •  ЛКМ ИЛИ ПРОБЕЛ',16,240,728,(190,173,216))
    elif state=='over':
        if fall<.7: knife(p.Vector2(240+fall*180,370+fall*fall*850),math.pi/2+fall*8)
    if state!='play':
        overlay=p.Surface((W,H),p.SRCALPHA);overlay.fill((16,9,35,155));screen.blit(overlay,(0,0))
        if state=='menu':
            screen.blit(bg,(0,0))
            now=p.time.get_ticks()/1000
            for j in range(58):
                p.draw.circle(screen,(100,72,146),((j*137)%480,int((j*73-18*now)%760)),1+j%2)
            text('KNIFE HIT',64,240,97)
            apple((169,151));text('Баланс: '+str(total+wallet.credit),20,262,151,'#ffc467')
            for j in range(3):
                rect=p.Rect(0,0,244+j*15,244+j*15)
                rect.center=(240,320)
                a=now*(-1)**j+j*2
                p.draw.arc(screen,('#9669ee','#fcbf61','#6197db')[j],rect,a,a+3.9,3)
            text('Рекорд: '+str(best)+'     Боссы: '+str(len(wins))+'/7',16,240,32)
            button('ИГРАТЬ',580)
            p.draw.rect(screen,'#6643a5',shop.SHOP,border_radius=15)
            text('МАГАЗИН',20,240,635,'#ffe39a')
            text('M • звук '+('вкл' if audio else 'выкл'),16,240,744)
        elif state=='over':
            if not revived:
                can=total+wallet.credit>=15
                p.draw.rect(screen,'#7347a6' if can else '#493658',shop.LIFE,border_radius=16)
                text('Продолжить за 15 яблок' if can else 'Для жизни нужно 15 яблок',20,240,310)
                text('Баланс: '+str(total+wallet.credit),16,240,359)
            text('ИГРА ОКОНЧЕНА',38,240,140);text('СЧЁТ',20,240,410);text(score,64,240,466);button('ЕЩЁ РАЗ',580);text('РЕКОРД: '+str(best),20,240,640)
        else: text('ПАУЗА',64,240,140);button('ПРОДОЛЖИТЬ',580)
        if state=='medals':
            screen.blit(bg,(0,0))
            medals.draw(screen,text,apple)
            button('НАЗАД',700)
        elif state=='shop':
            screen.blit(bg,(0,0))
            wallet.draw(screen,text,apple,total)
            button('НАЗАД',700)
        elif state=='gallery': gallery()
        else:
            p.draw.rect(screen,(69,46,109),collection_box,border_radius=16)
            p.draw.rect(screen,(96,57,102),medal_box,border_radius=16)
            text('ДОСТИЖЕНИЯ',20,355,700,'#ffdb98')
            art.draw(screen,equipped(),(41,700),-35,.52)
            text('КОЛЛЕКЦИЯ',20,137,700)
            if state=='menu':
                art.draw(screen,equipped(),(240,320+5*math.sin(now*2)),-30,2.6)
                text(art.styles[equipped()][0],26,240,478,p.Color(art.styles[equipped()][2]))
                rarity(equipped(),240,511)
    if state=='play': medals.notify(screen,text,dt)
    p.display.flip()
p.quit()
