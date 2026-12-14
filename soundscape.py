"""Three synchronized renders of BWV 846. No network access during playback."""
from pathlib import Path
import math
import random
import pygame as p

ROOT=Path(__file__).with_name('audio')
TRACKS=('piano','harp','cello')
MIX=((.9,.13,0),(.72,.28,0),(.32,.68,0),(.14,.86,0),
     (.65,.35,.08),(.81,.14,.12),(.24,.76,.05),(.48,.52,.1))
rng=random.Random()
clips={}
last={}
music=[]
levels=[0.,0.,0.]
volume=.8
enabled=True

def init():
    if not p.mixer.get_init(): return
    p.mixer.set_num_channels(20)
    p.mixer.set_reserved(3)
    for name in ('throw','hit','boss','apple','gold','break','reward','fail','tap'):
        clips[name]=[p.mixer.Sound(str(path)) for path in sorted(ROOT.glob(name+'*.ogg'))]
    layers=[p.mixer.Sound(str(ROOT/(name+'.ogg'))) for name in TRACKS]
    for j,sample in enumerate(layers):
        channel=p.mixer.Channel(j)
        channel.set_volume(0)
        channel.play(sample,loops=-1)
        music.append(channel)

def sound(name,on=True):
    if not on or volume<=0 or not clips.get(name): return
    choices=clips[name]
    sample=rng.choice([s for s in choices if s!=last.get(name)] or choices)
    last[name]=sample
    channel=p.mixer.find_channel()
    if not channel: return
    gain=volume*{'fail':.68,'throw':.68,'apple':.85,'gold':.84,'break':.9}.get(name,1)
    channel.set_volume(gain*rng.uniform(.91,1))
    channel.play(sample)

def update(dt,state,world,boss,volume_music,mute):
    global enabled
    if not music: return
    if mute and enabled:
        for i in range(3,20): p.mixer.Channel(i).stop()
    enabled=not mute
    playing=state in ('play','pause','over')
    blend=MIX[0 if not playing else 1 if world is None else 2+world]
    if playing and boss is not None:
        blend=(.66,.14,.42) if world is None else (.38,.43,.42)
    gain=volume_music/100*(.48 if state in ('pause','over') else 1)
    for i,c in enumerate(music):
        levels[i]+=(blend[i]*gain-levels[i])*(1-math.exp(-dt*2.35))
        c.set_volume(0 if mute or not volume_music else levels[i])
