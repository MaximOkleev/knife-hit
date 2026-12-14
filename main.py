import pygame as p
import math, random, json, os, sys
import effects as fx
import journeys as jr
import shop, player, views, bosses, icon, webbrowser
from medals import Medals
from pathlib import Path

import soundscape as mix
p.mixer.pre_init(32000,-16,2,512)
p.init()
W,H=480,760
screen=p.display.set_mode((W,H))
p.display.set_caption('Knife Hit • '+player.VERSION)
p.display.set_icon(icon.icon())
clock=p.time.Clock()
fonts={n:p.font.SysFont('arial',n,bold=True) for n in (16,20,26,38,64)}
C=p.Vector2(240,270)
R=100
folder=Path(__file__).parent
if getattr(sys,'frozen',False):
    folder=Path(os.environ['LOCALAPPDATA'])/'KnifeHit'
    folder.mkdir(parents=True,exist_ok=True)
save=folder/'record.json'
best=int(player.read(save).get('best',0))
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
groups=[levels,list(range(10,14)),art.BOSS_IDS,[],list(art.SERIES_INFO)]
campaign=None
route=0
progression=[0]*6
base_ids=levels+groups[1]+groups[2]
store_keys={v:k for k,v in shop.KNIVES.items()}
def available(i):
    if i in art.SERIES_INFO:
        world,j=art.SERIES_INFO[i]
        return progression[world]>=art.styles[i][1]
    if i in store_keys: return store_keys[i] in wallet.owned
    if i in groups[2]: return i in wins
    return art.styles[i][1] <= (total if i in groups[1] else cleared)

try:
    data=player.read(progress)
    progression=jr.load(data)
    cleared=max(0,int(data['cleared']))
    total=max(0,int(data.get('apples',0)))
    wins=set(data.get('wins',[])).intersection(groups[2])
    audio=data.get('sound',True)
    selected=int(data['selected'])
    if selected not in base_ids+groups[4] or not available(selected):
        selected=0
except (OSError,ValueError,TypeError,KeyError):
    cleared=selected=total=0
    wins=set();audio=True

profile=player.Player(data.get('profile',{}))
mix.volume=profile.volume/100
player.last_success=profile.data.get('last_success','')
mix.init()
chain=player.Chain()
wallet=shop.Wallet(data.get('wallet',{}) if isinstance(data,dict) else {})
def equipped():
    return selected if wallet.active[0]<0 else shop.KNIVES[wallet.active[0]]

medals=Medals(data.get('medals',{}) if isinstance(data,dict) else {})
def update_medals(initial=False):
    medals.sync(cleared,total,len(wins),sum(map(available,base_ids)),initial)


def persist():
    player.write(progress,dict(cleared=cleared,selected=selected,apples=total,
        wins=sorted(wins),sound=audio,medals=medals.stats,wallet=wallet.save(),profile=profile.data,journeys=progression))

update_medals(True)
wallet.grant(medals.completed)
persist()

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
    return prize

def knife(pos,a):
    center=pos+p.Vector2(math.cos(a),math.sin(a))*24
    art.draw(screen,equipped(),center,90-math.degrees(a))

open_box=p.Rect(100,674,280,52)
collection_box=p.Rect(16,674,218,52)
medal_box=p.Rect(246,674,218,52)
tabs=[p.Rect(6+94*i,91,92,40) for i in range(5)]
def pages():
    if page==4: return 6
    return max(1,(len(groups[page])+7)//8)

def slots():
    listed=art.SERIES[offset] if page==4 else groups[page][offset*8:offset*8+8]
    for j,i in enumerate(listed):
        yield i,p.Rect(16+j%2*228,139+j//2*110,220,104)

def rarity(i,x,y):
    rank=art.RARITY[i]
    text(art.TIERS[rank],16,x,y,art.TINT[rank])

def gallery():
    screen.blit(bg,(0,0))
    text('КОЛЛЕКЦИЯ',38,240,31)
    title=f'Все ножи: {sum(map(available,range(len(art.styles))))}/{len(art.styles)}    •    В разделе: {sum(map(available,groups[page]))}/{48 if page==3 else len(groups[page])}'
    if page==4: title=jr.WORLDS[offset][0]+'    •    '+str(sum(map(available,art.SERIES[offset])))+'/5'
    text(title,16,240,67,views.GOLD)
    for j,r in enumerate(tabs):
        p.draw.rect(screen,(134,76,210) if j==page else (56,38,86),r,border_radius=13)
        text(('Уровни','Яблоки','Боссы','Куплено','Серии')[j],16,*r.center)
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
            ('За полную серию' if i==art.SERIES[offset][-1] else f'Этап {goal}') if page==4 else
            f'Яблоки: {total} / {goal}' if page==1 else
            f'{fx.NAMES[art.BOSS_IDS.index(i)]} • ур. {goal}' if page==2 else f'Пройди уровень {goal}')
        text(status,16,x+19,y+83,(255,231,165) if active else (202,185,225))
    if pages()>1: shop.nav(screen,text,offset,pages())
    if not groups[page]:
        text('Здесь появятся купленные ножи',20,240,339)
        text('Загляни в магазин в главном меню',16,240,375)
    text((f'Пройдено уровней подряд: {cleared}','Считаются только собранные яблоки','Победи босса, чтобы получить нож','Покупки можно выбирать бесплатно','Заверши испытание, чтобы собрать серию')[page],16,240,648)
    button('НАЗАД',700)

def apple(pos,gold=False):
    x,y=pos
    if gold:
        p.draw.circle(screen,'#ffec70',pos,18,2)
    p.draw.circle(screen,'#d58a13' if gold else (180,35,65),(x-5,y),10)
    p.draw.circle(screen,'#ffdf39' if gold else (239,63,83),(x+5,y),10)
    p.draw.circle(screen,'white' if gold else (255,145,145),(x-7,y-4),3)
    p.draw.line(screen,(95,55,34),(x,y-6),(x+2,y-15),3)
    p.draw.ellipse(screen,(91,207,104),(x+1,y-17,12,6))

particles=[]
def burst(pos,col,n):
    for _ in range(n):
        a=random.uniform(0,math.tau); speed=random.uniform(40,290)
        particles.append([p.Vector2(pos),p.Vector2(math.cos(a),math.sin(a))*speed,random.uniform(.25,.8),random.randint(2,7),col])

def stage_setup():
    global stuck, apples, remaining, angle, flight, shake, transition, elapsed
    global boss,golden,spin
    boss=fx.boss(stage) if campaign is None else jr.boss(campaign,stage)
    stuck=[math.pi*1.5+i*.35 for i in range(min(stage-1,4))]
    # Leave room for the widest knife and the apple's leaf.
    apples=[]
    while len(apples)<2:
        candidate=random.random()*math.tau
        if all(distance(candidate,a)>=.40 for a in stuck+apples):
            apples.append(candidate)
    golden={a for a in apples if random.random()<.1}
    spin=0
    remaining=min(5+stage,10); angle=0.; flight=None; shake=0.; transition=0.; elapsed=0.

def start(count=True,world=None,first=1):
    global campaign
    campaign=world
    global chain
    chain=player.Chain()
    if count: profile.add("games")
    global revived,stage,score,collected,state,fall,notice,timer
    revived=False
    medals.streak=0
    notice=None;timer=0
    stage=first;score=0;collected=0;state='play';fall=0.;particles.clear();stage_setup()

def distance(a,b): return abs((a-b+math.pi)%math.tau-math.pi)

def record():
    global best
    if campaign is None and score>best:
        best=score
        try: player.write(save,{'best':best})
        except OSError: pass

popup=''
popup_time=0
def toast(label,tint=views.GOLD):
    global popup,popup_time,popup_color,popup_screen
    popup_screen=state
    popup=label
    popup_color=tint
    popup_time=1.6

def view_item(idx):
    global state,parent,preview_idx
    preview_idx=idx
    parent=state
    state='preview'

def adjust_volume(pos):
    global audio
    for rect,key in [(views.VOLUME,'volume'),(views.MUSIC,'music')]:
        if rect.collidepoint(pos):
            value=round((pos[0]-64)/3.52)
            setattr(profile,key,value)
            profile.data[key]=value
            mix.volume=profile.volume/100
            if value: audio=True
            return True
    return False

def modal(e,space):
    global state,selected,audio
    if space or open_box.collidepoint(e.pos):
        state=parent if state=='preview' else previous
        return
    pos=e.pos
    if state=='settings':
        if adjust_volume(pos):
            if views.VOLUME.collidepoint(pos): mix.sound('hit',audio)
            persist()
        elif views.CHECK.collidepoint(pos): player.check_async()
        elif views.DOWNLOAD.collidepoint(pos) and player.new_version:
            webbrowser.open(player.download_url())
        elif views.RELEASES.collidepoint(pos): webbrowser.open(player.RELEASES)
        elif views.CREDITS.collidepoint(pos): state='credits'
    elif state=='daily':
        if views.OPEN.collidepoint(pos):
            result=profile.open(wallet,shop.ITEMS)
            if result:
                rank,label=result
                toast(player.CHESTS[rank]+' • '+label,player.TINT[rank])
                mix.sound('reward',audio)
                persist()
        for r,i in zip(views.TASKS,profile.data['quests']):
            if r.collidepoint(pos) and profile.claim(i,wallet):
                mix.sound('apple',audio)
                toast('Задание выполнено  •  +15 яблок')
                persist()
    elif state=='preview' and views.BUY.collidepoint(pos):
        if preview_idx in store_keys and parent=='shop':
            if not wallet.buy(store_keys[preview_idx],total):
                toast(wallet.message)
                return
            toast(wallet.message)
        elif available(preview_idx):
            if preview_idx in store_keys: wallet.active[0]=store_keys[preview_idx]
            else: selected=preview_idx;wallet.active[0]=-1
            toast('Выбран нож «'+art.styles[preview_idx][0]+'»')
        else: return
        persist()
        mix.sound('reward',audio)
        state=parent
        toast(popup)

start(False);state='menu'
last_state=state
fade=0
if __name__=='__main__' and os.environ.get('SDL_VIDEODRIVER')!='dummy':
    player.check_async()
running=True
while running:
    dt=min(clock.tick(60)/1000,.035)
    if player.last_success and profile.data.get('last_success')!=player.last_success:
        profile.data['last_success']=player.last_success
        persist()
    if profile.refresh(): persist()
    popup_time=max(0,popup_time-dt)
    for e in p.event.get():
        if state=='settings' and e.type==p.MOUSEMOTION and e.buttons[0]:
            adjust_volume(e.pos)
        if state=='settings' and e.type==p.MOUSEBUTTONUP: persist()
        if e.type==p.KEYDOWN and e.key==p.K_m:
            audio=not audio
            persist()
            mix.sound('hit',audio)
        if e.type==p.QUIT: running=False
        if e.type==p.KEYDOWN and e.key==p.K_ESCAPE:
            if state=='credits': state='settings'
            elif state=='journeys': state='menu'
            elif state in ('route','finished'): state='journeys'
            elif state=='lottery': state='shop'
            elif state=='preview': state=parent
            elif state in ('gallery','medals','shop',*views.PANELS): state=previous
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
        if click and state not in ('play','settings'): mix.sound('tap',audio)
        if click or space:
            if state=='credits':
                if space or open_box.collidepoint(e.pos): state='settings'
            elif state=='menu' and click and jr.ENTRY.collidepoint(e.pos):
                state='journeys'
            elif state=='journeys':
                if space or open_box.collidepoint(e.pos): state='menu'
                else:
                    for j,r in enumerate(jr.CARDS):
                        if r.collidepoint(e.pos): route=j;state='route'
            elif state=='route':
                if click and open_box.collidepoint(e.pos): state='journeys'
                elif space or jr.START.collidepoint(e.pos): start(world=route,first=progression[route]%40+1)
                else:
                    for j,r in enumerate(jr.REWARDS):
                        if r.collidepoint(e.pos): view_item(art.SERIES[route][j])
            elif state=='finished':
                if space or open_box.collidepoint(e.pos): state='journeys'
            elif state=='lottery':
                if space or open_box.collidepoint(e.pos): state='shop'
                else:
                    for j,r in enumerate(shop.DRAW_ROWS):
                        if not r.collidepoint(e.pos): continue
                        if wallet.confirm!=j and wallet.pool(j):
                            wallet.confirm=j
                        else:
                            item=wallet.draw_random(j,total)
                            if item is None: toast(wallet.message)
                            else:
                                persist()
                                view_item(item)
                                mix.sound('reward',audio)
                                toast('Новый нож: '+art.styles[item][0])
            elif state in ('over','pause') and click and jr.EXIT.collidepoint(e.pos):
                state='journeys' if campaign is not None else 'menu'
            elif state in (*views.PANELS,'preview'):
                modal(e,space)
            elif state=='menu' and click and any(r.collidepoint(e.pos) for r in views.LINKS):
                previous=state
                state=next(name for name,r in zip(views.PANELS,views.LINKS) if r.collidepoint(e.pos))
            elif state=='menu' and click and p.Rect(105,165,270,300).collidepoint(e.pos):
                view_item(equipped())
            elif state=='shop':
                if space or open_box.collidepoint(e.pos): state=previous
                elif shop.RANDOM.collidepoint(e.pos):
                    wallet.confirm=None
                    state='lottery'
                elif wallet.tab==0 and any(r.collidepoint(e.pos) for _,r in wallet.entries()):
                    view_item(next(shop.KNIVES[i] for i,r in wallet.entries() if r.collidepoint(e.pos)))
                else:
                    wallet.message=''
                    changed=wallet.click(e.pos,total)
                    if wallet.message: toast(wallet.message)
                    if changed:
                        persist()
                        mix.sound('reward',audio)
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
                        if r.collidepoint(e.pos): view_item(i)
            elif state in ('menu','over','pause') and click and medal_box.collidepoint(e.pos):
                previous=state
                state='medals'
            elif state in ('menu','over','pause') and click and collection_box.collidepoint(e.pos):
                previous=state
                groups[3]=[shop.KNIVES[k] for k in shop.CATEGORIES[0] if k in wallet.owned]
                page=next(j for j,g in enumerate(groups) if equipped() in g)
                offset=art.SERIES_INFO[equipped()][0] if page==4 else groups[page].index(equipped())//8
                state='gallery'
            elif state in ('menu','over'):
                if state=='menu':
                    if space or jr.PLAY.collidepoint(e.pos): start()
                elif space or p.Rect(100,553,280,54).collidepoint(e.pos):
                    start(world=campaign,first=stage if campaign is not None else 1)
            elif state=='pause':
                if space or p.Rect(100,553,280,54).collidepoint(e.pos): state='play'
            elif state=='play' and flight is None and transition<=0:
                mix.sound('throw',audio)
                flight=620.
                profile.add('shots')
                key=str(equipped())
                profile.usage[key]=profile.usage.get(key,0)+1
    if state=='play':
        profile.add('time',dt)
        elapsed+=dt
        if transition<=0:
            chain.tick(dt)
            spin+=dt*(.53 if chain.slow else 1)
        timer=max(0,timer-dt)
        speed=1.25+.22*min(stage,8)+1.55*(1-math.exp(-max(0,stage-8)/42))
        direction=1 if stage%2 else -1
        if stage>=3: direction*=1 if math.sin(elapsed*.8)>-.45 else -1
        velocity=jr.motion(campaign,stage,spin,remaining) if campaign is not None else fx.motion(boss,spin,remaining,flight is not None) if boss is not None else speed*direction*(1+.25*math.sin(elapsed*2))
        if transition<=0: angle=(angle+dt*velocity*(.53 if chain.slow else 1))%math.tau
        shake=max(0,shake-dt*35)
        if transition>0:
            if unlocked and duration-transition<.6<=duration-transition+dt:
                mix.sound('reward',audio)
            transition-=dt
            if transition<=0:
                if campaign is not None and stage==40:
                    state='finished'
                else:
                    stage+=1;stage_setup();chain.flash=0
        elif flight is not None:
            flight-=dt*1500
            if flight<=C.y+R:
                hit=(math.pi/2-angle)%math.tau
                hazard=any(distance(hit,k)<(.395 if boss==10 else .18) for k in bosses.hazards(boss,spin))
                if hazard or any(distance(hit,k)<.21 for k in stuck):
                    chain=player.Chain()
                    persist()
                    mix.sound('fail',audio);state='over';fall=0.;burst(C+p.Vector2(0,R),(240,230,220),20);record()
                else:
                    if remaining>1: mix.sound('boss' if boss is not None else 'hit',audio)
                    stuck.append(hit);remaining-=1;shake=7
                    burst(C+p.Vector2(0,R),(225,161,88),14)
                    fruit=0
                    perfect=False
                    for a in apples[:]:
                        if distance(hit,a)<.24:
                            perfect |= distance(hit,a)<.06
                            amount=5 if a in golden else 1
                            fruit+=amount
                            for _ in range(amount):
                                prize=reward()
                                if prize is not None: notice=prize;timer=2.5
                            mix.sound('gold' if amount==5 else 'apple',audio)
                            apples.remove(a)
                            collected+=amount
                            burst(C+p.Vector2(0,R+10),'#ffdf4f' if amount==5 else '#ff425a',20)
                    medals.hit(bool(fruit))
                    points=chain.hit(perfect,fruit,remaining==0)
                    score+=points
                    profile.add('hits')
                    profile.add('points',points)
                    profile.add('fruit',fruit)
                    if perfect: profile.add('perfect')
                    profile.stats['combo']=max(profile.stats.get('combo',0),chain.combo)
                    record()
                    if remaining==0:
                        profile.add('stages')
                        if boss is not None: profile.add('bosses')
                        medals.finish(elapsed,boss)
                        if campaign is not None:
                            earned=jr.advance(progression,campaign,stage)
                            unlocked=extra=None
                            if earned:
                                selected=unlocked=art.SERIES[campaign][earned[-1]]
                                extra=art.SERIES[campaign][earned[0]]
                                wallet.active[0]=-1
                        else:
                            unlocked=reward(stage)
                            extra=unlocked
                        if campaign is None and boss is not None and art.BOSS_IDS[boss] not in wins:
                            wallet.active[0]=-1
                            selected=unlocked=art.BOSS_IDS[boss]
                            wins.add(selected)
                            persist()
                        pieces=fx.scatter(boss,angle)
                        duration=transition=2.9 if unlocked else .85
                        mix.sound('break',audio)
                        burst(C,fx.COLORS[boss] if boss is not None else (222,145,78),65)
                    update_medals()
                    wallet.grant(medals.completed)
                    persist()
                flight=None
    elif state=='over': fall+=dt
    elif state=='menu': angle+=dt*.7
    if state!='pause':
        for q in particles[:]:
            q[0]+=q[1]*dt;q[1].y+=420*dt;q[2]-=dt
            if q[2]<=0: particles.remove(q)
    location=wallet.active[1]
    screen.blit(jr.background(campaign) if campaign is not None else bg if location<0 else shop.scene(location),(0,0))
    for i in range(8 if location<0 and campaign is None else 0):
        x=30+i*65;p.draw.line(screen,(42,29,70),(240,270),(x-30,760),2)
    center=C+p.Vector2(random.uniform(-shake,shake),random.uniform(-shake,shake))
    if transition<=0:
        for k in stuck:
            a=k+angle;knife(center+p.Vector2(math.cos(a),math.sin(a))*R,a)
        fx.target(screen,center,boss,angle,spin)
        for k in apples:
            a=k+angle;apple(center+p.Vector2(math.cos(a),math.sin(a))*(R+12),k in golden)
    elif duration-transition<.6:
        fx.debris(screen,pieces,duration-transition,angle)
        phase=(duration-transition)/.6
        p.draw.circle(screen,'#ffcf68',C,round(100+180*phase),max(1,int(8*(1-phase))))
        text('КРИТИЧЕСКИЙ УДАР',26,240,270,views.GOLD)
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
        if campaign is None: text('УРОВЕНЬ '+str(stage),20,240,42)
        else:
            text(jr.WORLDS[campaign][0],16,240,20,jr.COLORS[campaign*4])
            text(f'ЭТАП {stage}/40',20,240,43)
        if boss is not None and transition<=0:
            text(('БОСС  •  ' if campaign is None else 'СТРАЖ  •  ')+fx.NAMES[boss].upper(),20,240,478,fx.COLORS[boss])
        if transition<=0:
            if boss in (9,10,11,16): text('Избегай красных участков',16,240,500)
            if chain.combo: text('Серия '+str(chain.combo),16,73,78,views.GOLD)
            if chain.slow: text('Замедление',16,400,78,'#8effef')
            if chain.flash: text(chain.label,20,240,526,views.GOLD)
        text(score,26,240,74)
        text('РЕКОРД '+str(best) if campaign is None else f'Ножи {sum(map(available,art.SERIES[campaign]))}/5',16,75,45,(188,172,211))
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
            views.menu(screen,text,apple,best,len(wins),total+wallet.credit,equipped(),not profile.data['opened'])
            for rect,title,tint in [(jr.ENTRY,'ИСПЫТАНИЯ','#a04277'),(jr.PLAY,'ИГРАТЬ','#9150e2')]:
                views.panel(screen,rect,tint)
                text(title,20,*rect.center)
            p.draw.rect(screen,'#6643a5',shop.SHOP,border_radius=15)
            text('МАГАЗИН',20,240,639,'#ffe39a')
        elif state=='over':
            if not revived:
                can=total+wallet.credit>=15
                p.draw.rect(screen,'#7347a6' if can else '#493658',shop.LIFE,border_radius=16)
                text('Продолжить за 15 яблок' if can else 'Для жизни нужно 15 яблок',20,240,310)
                text('Баланс: '+str(total+wallet.credit),16,240,359)
            text('ИГРА ОКОНЧЕНА',38,240,140);text('СЧЁТ',20,240,410);text(score,64,240,466);button('ЕЩЁ РАЗ',580);text('РЕКОРД: '+str(best),20,240,640)
        else: text('ПАУЗА',64,240,140);button('ПРОДОЛЖИТЬ',580)
        if state in ('pause','over'):
            views.panel(screen,jr.EXIT)
            text('К испытаниям' if campaign is not None else 'В главное меню',16,*jr.EXIT.center)
        if state=='credits':
            screen.blit(bg,(0,0))
            views.credits(text)
            button('НАЗАД',700)
        elif state in ('journeys','route','finished','lottery'):
            screen.blit(bg,(0,0))
            if state=='journeys': views.campaigns(screen,text,progression)
            elif state=='route': views.route(screen,text,route,progression[route])
            elif state=='lottery': views.lottery(screen,text,wallet,total)
            else:
                text('СЕРИЯ СОБРАНА',38,240,104,views.GOLD)
                text(jr.WORLDS[campaign][0],26,240,161)
                final=art.SERIES[campaign][-1]
                art.draw(screen,final,(240,343),-30,3)
                text(art.styles[final][0],26,240,530)
                text('40 этапов   •   4 стража   •   5 ножей',20,240,590)
            button('К ИСПЫТАНИЯМ' if state=='finished' else 'НАЗАД',700)
        elif state in (*views.PANELS,'preview'):
            screen.blit(bg,(0,0))
            if state=='stats':
                views.stats(screen,text,profile,medals.stats['bosses'],sum(map(available,range(len(art.styles)))))
            elif state=='daily': views.daily(screen,text,profile)
            elif state=='settings': views.settings(screen,text,profile,audio)
            else:
                action='Выбрать' if available(preview_idx) else 'Пока закрыто'
                if parent=='lottery': action='Уже выбран'
                if parent=='shop':
                    key=store_keys[preview_idx]
                    if key not in wallet.owned: action=f'Купить за {shop.ITEMS[key][2]} яблок'
                    elif wallet.active[0]==key: action='Снять'
                views.preview(screen,text,preview_idx,action)
            button('НАЗАД',700)
        elif state=='medals':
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
    if state=='play': medals.notify(screen,text,dt)
    if popup_time>0 and state==popup_screen: views.animate(screen,text,popup,popup_time,popup_color)
    if state!=last_state:
        if last_state in ('preview','gallery','daily','shop') and popup_time and state!=popup_screen: popup_time=0
        fade=.15
        last_state=state
    if fade>0:
        fade=max(0,fade-dt)
        curtain=p.Surface((W,H),p.SRCALPHA)
        curtain.fill((15,5,35,int(850*fade)))
        screen.blit(curtain,(0,0))
    mix.update(dt,state,campaign,boss,profile.music,not audio)
    p.display.flip()
persist()
p.quit()
