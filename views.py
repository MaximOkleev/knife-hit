"""Screens and decorations using the game's logical 480 by 760 canvas."""
import math
import pygame as p
import collection as art
import player
import shop

GOLD='#ffcf73'
MUTED='#c5b6ec'
PANELS=('daily','stats','settings')
LINKS=[p.Rect(15+i*152,488,146,47) for i in range(3)]
OPEN=p.Rect(72,260,336,49)
TASKS=[p.Rect(18,362+i*94,444,83) for i in range(3)]
VOLUME=p.Rect(64,130,353,38)
MUSIC=p.Rect(64,216,353,38)
CHECK=p.Rect(35,378,410,52)
DOWNLOAD=p.Rect(35,443,410,52)
RELEASES=p.Rect(35,508,410,47)
CREDITS=p.Rect(47,609,386,45)
FILTERS=[p.Rect(14+i*228,632,224,36) for i in range(2)]
BUY=p.Rect(62,570,356,64)

def panel(s,r,col='#392856',edge=None):
    p.draw.rect(s,'#130d27',r.move(0,4),border_radius=15)
    p.draw.rect(s,col,r,border_radius=15)
    if edge: p.draw.rect(s,edge,r,2,border_radius=15)

def stars(s,t):
    for j in range(50):
        p.draw.circle(s,'#725698',((j*137)%480,int((j*73-18*t)%760)),1+j%2)

def menu(s,text,apple,best,wins,balance,idx,ready):
    t=p.time.get_ticks()/1000
    stars(s,t)
    text('РЕКОРД  '+str(best),16,83,29,MUTED)
    text('БОССЫ  '+str(wins)+'/17',16,240,29,MUTED)
    apple((374,30));text(balance,16,428,30,GOLD)
    text('KNIFE HIT',64,240,99)
    text('ШЕСТЬ МИРОВ    •    '+player.VERSION,16,240,151,GOLD)
    for j in range(3):
        rect=p.Rect(0,0,208+j*14,208+j*14)
        rect.center=(240,290)
        a=t*(-1)**j+j*2
        p.draw.arc(s,('#9669ee','#fcbf61','#6197db')[j],rect,a,a+3.9,3)
    art.draw(s,idx,(240,290+4*math.sin(2*t)),-32,2.4)
    text(art.styles[idx][0],26,240,431,art.styles[idx][2])
    text('Нажми на нож для просмотра',16,240,462,MUTED)
    for i,r in enumerate(LINKS):
        panel(s,r,'#523874' if i else '#853f79')
        text(('Награды','Статистика','Настройки')[i],16,*r.center)
        if i==0 and ready: p.draw.circle(s,GOLD,(r.right-12,r.top+9),5)
    text('Пробел — играть    •    M — звук',16,240,744,MUTED)

def daily(s,text,profile):
    d=profile.data
    text('НАГРАДЫ',38,240,38)
    text(f"Дней подряд: {d['days']}    •    7-й день — легендарный сундук",16,240,79,GOLD)
    for j in range(7):
        r=p.Rect(42+j*58,104,48,30)
        panel(s,r,'#9751dd' if j<=(d['days']-1)%7 else '#382653')
        text(j+1,16,*r.center,GOLD if j==6 else 'white')
    dy=int(3*math.sin(p.time.get_ticks()*.004))
    for j in range(12):
        q=p.Vector2(240,198)+p.Vector2(94,0).rotate(j*30+p.time.get_ticks()*.02)
        if 146<q.y<249:p.draw.circle(s,GOLD,q,2)
    for rect,col in [((176,163+dy,128,78),GOLD),((182,171+dy,116,64),'#8e3b99'),
                     ((176,191+dy,128,8),GOLD),((225,182+dy,30,30),GOLD)]:
        p.draw.rect(s,col,rect,border_radius=6)
    p.draw.circle(s,'#512056',(240,196+dy),5)
    panel(s,OPEN,'#45345e' if d['opened'] else '#9556df')
    text('Сегодня уже открыт' if d['opened'] else 'Открыть сундук',20,*OPEN.center)
    text('ЗАДАНИЯ ДНЯ',20,240,338,MUTED)
    for r,i in zip(TASKS,d['quests']):
        name,key,goal=player.QUESTS[i]
        value=min(d['counts'].get(key,0),goal)
        done=i in d['claims']
        panel(s,r,edge=GOLD if value>=goal and not done else None)
        text(name,16,176,r.top+24)
        text('Получено' if done else 'Забрать +15' if value==goal else '+15 яблок',16,396,r.top+24,GOLD)
        p.draw.rect(s,'#1b1330',(39,r.top+52,291,9),border_radius=4)
        if value:p.draw.rect(s,'#b586ff',(39,r.top+52,291*value/goal,9),border_radius=4)
        text(f'{value} / {goal}',16,394,r.top+56,MUTED)

def stats(s,text,profile,defeated,owned):
    st=profile.stats
    hits,throws=st.get('hits',0),st.get('shots',0)
    seconds=int(st.get('time',0))
    fav=max(profile.usage,key=profile.usage.get,default=None)
    rows=[('Партий',st.get('games',0)),('Бросков',throws),('Попаданий',hits),
          ('Точность',f'{hits/max(1,throws):.1%}'),('Лучшее комбо',st.get('combo',0)),
          ('Идеальных попаданий',st.get('perfect',0)),('Время в игре',f'{seconds//3600}:{seconds//60%60:02}:{seconds%60:02}'),
          ('Любимый нож',art.styles[int(fav)][0] if fav else '—'),('Побед над боссами',defeated),
          ('Коллекция ножей',f'{owned}/{len(art.styles)}  •  {owned/len(art.styles):.0%}')]
    text('СТАТИСТИКА',38,240,49)
    text('Броски, серии и время учитываются с 1.4.0',16,240,91,MUTED)
    for j,(label,value) in enumerate(rows):
        r=p.Rect(22,120+j*52,436,45)
        panel(s,r)
        text(label,16,144,r.centery)
        text(value,16,354,r.centery,GOLD)

def settings(s,text,profile,audio):
    text('НАСТРОЙКИ',38,240,52)
    for r,label,val,col in [(VOLUME,'Эффекты',profile.volume,GOLD),(MUSIC,'Музыка',profile.music,'#89e6da')]:
        y=r.centery
        text(f'{label}   •   {val}%',20,240,y-36,col)
        p.draw.line(s,'#56427e',(64,y),(416,y),9)
        x=64+round(val*3.52)
        p.draw.line(s,col,(64,y),(x,y),9)
        p.draw.circle(s,'white',(x,y),11)
    text('M  •  '+('Звук включён' if audio else 'Весь звук выключен'),16,240,279,MUTED)
    text(player.update,20,240,319,GOLD)
    text('Успешная проверка: '+(player.last_success or 'ещё не было'),16,240,349,MUTED)
    for r,label in [(CHECK,'Проверить обновления'),(DOWNLOAD,'Скачать обновление'),(RELEASES,'Все релизы на GitHub')]:
        inactive=r==DOWNLOAD and not player.new_version
        panel(s,r,'#2c2141' if inactive else '#7845b2' if r==DOWNLOAD else '#493264')
        text(label,20,*r.center,'#998aaa' if inactive else 'white')
    text('v'+player.VERSION+'   •   Звук и облик',16,240,594,GOLD)
    panel(s,CREDITS)
    text('Музыка и авторы звуков',16,*CREDITS.center,MUTED)

def preview(s,text,i,action):
    t=p.time.get_ticks()*.001
    stars(s,t)
    text(art.styles[i][0],38,240,61)
    tier=art.RARITY[i]
    text(art.TIERS[tier],20,240,111,art.TINT[tier])
    art.draw(s,i,(240,341),-25+13*math.sin(t),4.15)
    panel(s,BUY,'#804ac8')
    text(action,20,*BUY.center)

def animate(s,text,label,t,accent):
    r=p.Rect(34,0,412,62)
    r.centery=round(350+min(.3,t)*180)
    panel(s,r,'#362451',accent)
    text(label,16,*r.center,accent)
    for j in range(20):
        q=p.Vector2(r.center)+p.Vector2(65+130*(1-t/2),0).rotate(j*18+t*25)
        if not r.collidepoint(q):p.draw.circle(s,accent,q,2+j%3)
import journeys as jr
import effects as fx

def campaigns(s,text,progress):
    text('ИСПЫТАНИЯ',38,240,40)
    text(f'Этапы  {sum(progress)} / 240     •     Стражи  {sum(n//10 for n in progress)} / 24',16,240,78,GOLD)
    for i,r in enumerate(jr.CARDS):
        n=progress[i]
        accent=jr.COLORS[i*4]
        panel(s,r,'#322450',accent)
        x,y=r.centerx,r.top
        img=p.transform.rotozoom(fx.disc(jr.BASE+i*4+min(3,n//10)),p.time.get_ticks()*.012,.35)
        s.blit(img,img.get_rect(center=(x,y+45)))
        text(jr.WORLDS[i][0],20,x,y+99,accent)
        text(f'{n} / 40   •   Серия {5 if n==40 else n//10}/5',16,x,y+126)
        p.draw.rect(s,'#190f31',(x-89,y+144,178,6),border_radius=3)
        if n:p.draw.rect(s,accent,(x-89,y+144,round(178*n/40),6),border_radius=3)
    text('Каждый пройденный этап сохраняется',16,240,650,MUTED)

def route(s,text,i,n):
    name,_,rule,guards,_=jr.WORLDS[i]
    accent=jr.COLORS[i*4]
    text(name,38,240,50,accent)
    text(rule,20,240,100)
    text(f'Этапы  {n} / 40    •    Серия  {5 if n==40 else n//10} / 5',16,240,145,GOLD)
    for j,r in enumerate(jr.REWARDS):
        idx=art.SERIES[i][j]
        info=art.styles[idx]
        done=n>=info[1]
        panel(s,r,'#31234c',accent if done else None)
        art.draw(s,idx,(70,r.centery),-55,.82)
        text(info[0],20,207,r.top+22,info[2])
        desc=f'{10*(j+1)}  •  {guards.split()[j]}' if j<4 else 'За полную серию'
        text(desc,16,207,r.top+48,MUTED)
        text('Открыт' if done else 'Закрыт',16,393,r.centery,GOLD if done else MUTED)
    panel(s,jr.START,'#8744ce')
    text('Пройти заново' if n==40 else f'Играть  •  этап {n+1}',26,*jr.START.center)

def lottery(s,text,wallet,total):
    text('СЛУЧАЙНЫЙ НОЖ',38,240,45)
    text(f'Баланс: {total+wallet.credit} яблок',20,240,90,GOLD)
    text('Только новые ножи. Все шансы в группе равны.',16,240,125,MUTED)
    for j,r in enumerate(shop.DRAW_ROWS):
        lo,hi,cost=shop.BANDS[j]
        keys=wallet.pool(j)
        panel(s,r,edge=GOLD if wallet.confirm==j else None)
        if keys:
            art.draw(s,shop.KNIVES[keys[0]],(61,r.centery),-43,.85)
        text(f'Цена в магазине: {lo}–{hi}',16,202,r.y+27)
        text(f'Осталось: {len(keys)}',16,202,r.y+54,MUTED)
        text(('Да, за ' if wallet.confirm==j else 'За ')+str(cost) if keys else 'Собрано',16,393,r.centery,GOLD)
    text('Выбери цену в яблоках и нажми ещё раз',16,240,642,MUTED)


def credits(text):
    text('ЗВУК И МУЗЫКА',38,240,56)
    lines=[
        'Иоганн Себастьян Бах',
        'Прелюдия до мажор, BWV 846',
        'Хорошо темперированный клавир, том I',
        'Mutopia-2011/09/12-5  •  Public Domain',
        'Набор нот — Tobias Erbsland и соавторы',
        'Транспозиция и новое исполнение для игры',
        'Фортепиано, арфа и виолончель',
        'Сэмплы — nbrosowsky / tonejs-instruments',
        'github.com/nbrosowsky/tonejs-instruments',
        'creativecommons.org/licenses/by/3.0/',
        'Обработка тембра, высоты и динамики',
        'Эффекты — Kenney и OpenGameArt • CC0',
        'Impact Sounds, Interface Sounds',
        '100 CC0 Metal and Wood SFX']
    for i,line in enumerate(lines):
        text(line,20 if i in (0,6,11) else 16,240,119+37*i,GOLD if i in (0,6,11) else MUTED)
