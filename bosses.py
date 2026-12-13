"""Additional rotating targets. All hazard angles are relative to the disc."""
import math
import pygame as p

NAMES=('Тыква','Шестерёнка','Кактус','Пицца','Сатурн','Реактор','Портал','Глаз','Ядро','Дракон')
LEVELS=(30,35,40,45,55,60,70,80,90,150)
COLORS=('#ff982d','#b0c1db','#8de963','#ffc853','#ffbe82','#b6ef43','#ce81ff','#5fe3ed','#ff694f','#ff537d')
V=p.Vector2

def speed(b,t,left,flying):
    if b==7: return 0 if t%2.1>1.55 else 3.2
    if b==8: return 4.1 if t%.46<.29 else .15
    if b==9: return 2.45
    if b==10: return 2.6+math.sin(t*2)
    if b==11: return -2.55
    if b==12: return 2.1+3.1*max(0,math.sin(t*3))
    if b==13: return 3.8 if int(t/1.3)%2 else -3.1
    if b==14: return 4.7 if flying else 2.05
    if b==15: return 2.3 if left>7 else -3.4 if left>4 else 4.8
    return (3.4+1.6*math.sin(t*3))*(1 if int(t/2)%2 else -1)

def hazards(b,t):
    if b==9: return [t*1.1,t*1.1+math.pi]
    if b==10: return [int(t/1.5)*math.pi/4] if t%1.5<1.1 else []
    if b==11: return [t*4.4]
    if b==16: return [t*1.9,t*1.9+math.pi] if t%3<2 else []
    return []

def draw(s,b):
    c=V(106,106)
    color=COLORS[b-7]
    dark='#261538'
    def circle(r,col,w=0): p.draw.circle(s,col,c,r,w)
    def pt(r,a): return c+V(r,0).rotate(a)
    def poly(col,*pts): p.draw.polygon(s,col,pts)
    def line(col,a,z,w): p.draw.line(s,col,a,z,w)
    circle(102,color)
    if b==7:
        for i in (68,112,154):
            p.draw.ellipse(s,'#bf4817',(106-i//2,11,i,190),5)
        for d in (-1,1):
            poly(dark,(106+60*d,67),(106+25*d,95),(106+58*d,95))
        poly(dark,(45,116),(89,134),(106,122),(127,139),(167,115),(140,160),(83,160))
        poly('#7fbd41',(91,27),(97,4),(118,7),(114,26))
    elif b==8:
        circle(95,'#495674')
        for a in range(0,360,30):
            poly(color,pt(74,a-11),pt(103,a-7),pt(103,a+7),pt(74,a+11))
            line(color,pt(23,a),pt(70,a),9)
        circle(77,color,10);circle(32,color);circle(19,dark)
    elif b==9:
        circle(95,'#169268')
        for a in range(0,360,30):
            line('#56c965',pt(10,a),pt(93,a),13)
            for r in (38,69):
                poly('#fffcb3',pt(r,a-6),pt(r+15,a),pt(r,a+6))
        for a in range(0,360,60): p.draw.circle(s,'#ff709a',pt(12,a),11)
        circle(10,'#ffee83')
    elif b==10:
        circle(92,'#bf442e');circle(86,'#ffdb68')
        for a in range(0,360,45):
            line('#af5727',c,pt(99,a+22.5),3)
            p.draw.circle(s,'#e74438',pt(60,a),15)
            p.draw.circle(s,'#488b47',pt(34,a+8),6)
    elif b==11:
        circle(99,'#2b1c50')
        for j in range(35): p.draw.circle(s,'white',pt(80+j%16,j*137),1)
        circle(70,color)
        for y in range(-48,60,18):
            x=math.sqrt(68**2-y*y)
            line('#c87660',c+V(-x,y),c+V(x,y),7)
        p.draw.ellipse(s,'#fff2a1',(7,77,198,58),7)
    elif b==12:
        circle(92,dark)
        for a in range(0,360,120):
            poly(color,c,*[pt(82,k) for k in range(a,a+61,4)])
        circle(31,dark);circle(21,color);circle(13,'white')
    elif b==13:
        circle(98,'#231243')
        for j in range(6):
            p.draw.lines(s,['#9a4ff0','#7eebff'][j%2],False,
                         [pt(93-i*.62,j*60+i*2) for i in range(120)],6)
        circle(26,'#140c2e')
    elif b==14:
        circle(94,'#faf1ed')
        for a in range(0,360,24): line('#df8792',pt(90,a),pt(72,a+7),2)
        circle(63,color);circle(52,'#1986a4');circle(36,dark)
        p.draw.circle(s,'white',(85,82),15)
    elif b==15:
        circle(98,dark)
        for r in range(86,20,-16):
            p.draw.polygon(s,color,[pt(r,a+r) for a in range(0,360,60)],6)
        circle(25,'#ffb545');circle(13,'white')
    else:
        circle(96,'#71123e')
        for d in (-1,1):
            def face(col,*pts): poly(col,*[(106+d*x,y) for x,y in pts])
            face('#ffd271',(20,66),(64,22),(55,91))
            face(color,(0,40),(80,70),(47,142),(0,184))
            face(dark,(12,111),(66,81),(44,119))
            face('#ffec5d',(21,111),(52,93),(36,113))
            face(dark,(7,155),(26,139),(21,158))

def overlay(s,c,b,angle,t):
    for rel in hazards(b,t):
        a=math.degrees(angle+rel)
        def pt(r,d=0): return c+V(r,0).rotate(a+d)
        if b==10:
            p.draw.polygon(s,'#201432',[c,*[pt(105,j) for j in range(-22,23)]])
        elif b==11:
            p.draw.circle(s,'#dac7ff',c,113,2)
            p.draw.circle(s,'#ff8250',pt(112),15)
            p.draw.circle(s,'#ffefd1',pt(108),7)
        else:
            p.draw.polygon(s,'#ff2954',[pt(91,-10),pt(132),pt(91,10)])
        p.draw.lines(s,'#ff436c',False,[pt(102,j) for j in range(-22 if b==10 else -10,23 if b==10 else 11)],5)
