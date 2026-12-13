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
VOLUME=p.Rect(64,186,352,36)
FULL=p.Rect(38,268,404,58)
CHECK=p.Rect(38,364,404,58)
DOWNLOAD=p.Rect(38,438,404,58)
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
    text('ЗВЁЗДНЫЙ СЕЗОН    •    '+player.VERSION,16,240,151,GOLD)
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
    text('Пробел — играть    •    F11 — полный экран',16,240,744,MUTED)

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

def settings(s,text,profile,audio,full):
    text('НАСТРОЙКИ',38,240,52)
    text('Громкость  •  '+(str(profile.volume)+'%' if audio else 'выкл.'),20,240,142)
    p.draw.line(s,'#56427e',(64,204),(416,204),10)
    x=64+round(profile.volume*3.52)
    p.draw.line(s,GOLD,(64,204),(x,204),10)
    p.draw.circle(s,'white',(x,204),12)
    for r,label in [(FULL,'Оконный режим' if full else 'На весь экран  •  F11'),
                    (CHECK,'Проверить обновления'),(DOWNLOAD,'Релизы на GitHub')]:
        panel(s,r)
        text(label,20,*r.center)
    text('v'+player.VERSION+'   •   '+player.update,16,240,546,GOLD)
    text('M — включить или выключить звук',16,240,601,MUTED)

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
