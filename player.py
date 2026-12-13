"""Persistent player data and the local calendar."""
import json
import random
from datetime import date
from pathlib import Path
import threading
import urllib.request
import re

VERSION='1.4.1'
LATEST='https://github.com/MaximOkleev/knife-hit/releases/latest'
update='Проверка…'

def check_version():
    global update
    try:
        req=urllib.request.Request('https://api.github.com/repos/MaximOkleev/knife-hit/releases/latest',
                                   headers={'User-Agent':'KnifeHit/'+VERSION})
        with urllib.request.urlopen(req,timeout=5) as res:
            tag=json.loads(res.read(256000))['tag_name'].lstrip('v')
        if not re.fullmatch(r'\d+\.\d+\.\d+',tag): raise ValueError()
        newer=tuple(map(int,tag.split('.')))>tuple(map(int,VERSION.split('.')))
        update='Доступна '+tag if newer else 'Версия актуальна'
    except (OSError,ValueError,KeyError,TypeError):
        update='Нет связи с GitHub'

def check_async():
    threading.Thread(target=check_version,daemon=True).start()

def read(path):
    for candidate in (path,path.with_suffix('.bak')):
        try:
            obj=json.loads(candidate.read_text(encoding='utf8'))
            if isinstance(obj,dict) and ('best' if path.stem=='record' else 'cleared') in obj:
                return obj
        except (ValueError,OSError): pass
    return {}

def write(path,obj):
    tmp=path.with_suffix('.tmp')
    old=read(path)
    if old:
        tmp.write_text(json.dumps(old),encoding='utf8')
        tmp.replace(path.with_suffix('.bak'))
        snapshot=path.with_suffix('.pre140.bak')
        if not snapshot.exists():
            snapshot.write_text(json.dumps(old),encoding='utf8')
    tmp.write_text(json.dumps(obj),encoding='utf8')
    tmp.replace(path)

QUESTS=(('Попади 15 раз','hits',15),('Собери 4 яблока','fruit',4),
        ('Пройди 3 уровня','stages',3),('Сделай 2 точных попадания','perfect',2),
        ('Набери 80 очков','points',80),('Победи босса','bosses',1))
CHESTS=('Обычный','Редкий','Эпический','Легендарный')
TINT=('#cef5df','#7fcfff','#df9aff','#ffcb63')

class Player:
    def __init__(self,data):
        self.data=data
        self.stats=data.setdefault('stats',{})
        self.usage=data.setdefault('usage',{})
        self.volume=data.setdefault('volume',80)
        self.refresh()

    def refresh(self,today=None):
        today=today or date.today().toordinal()
        old=self.data.get('day',0)
        if old<today:
            days=self.data.get('days',0)+1 if old==today-1 else 1
            self.data.update(day=today,days=days,opened=False,claims=[],counts={},
                             quests=random.Random(today).sample(range(len(QUESTS)),3))
        return old<today

    def add(self,key,value=1):
        self.stats[key]=self.stats.get(key,0)+value
        if key!='time':
            counts=self.data['counts']
            counts[key]=counts.get(key,0)+value

    def claim(self,i,wallet):
        d=self.data
        if i not in d['quests'] or i in d['claims']: return False
        _,key,target=QUESTS[i]
        if d['counts'].get(key,0)<target: return False
        wallet.credit+=15
        d['claims'].append(i)
        return True

    def open(self,wallet,items):
        d=self.data
        if d['opened']: return None
        d['opened']=True
        rank=3 if d['days']%7==0 else random.choices(range(4),weights=(55,30,12,3))[0]
        lo,hi=(0,30,100,350,9999)[rank:rank+2]
        pool=[i for i,entry in enumerate(items) if i not in wallet.owned and lo<=entry[2]<hi]
        if pool:
            item=random.choice(pool)
            wallet.owned.add(item)
            return rank,items[item][1]
        amount=(15,35,75,150)[rank]
        wallet.credit+=amount
        return rank,f'+{amount} яблок'

class Chain:
    def __init__(self):
        self.combo=self.window=self.slow=self.flash=0
        self.label=''

    def tick(self,dt):
        self.slow=max(0,self.slow-dt)
        self.flash=max(0,self.flash-dt)
        self.window=max(0,self.window-dt)
        if not self.window: self.combo=0

    def hit(self,perfect,fruit,final):
        self.combo+=1
        self.window=1.35
        if self.combo%5==0: self.slow=1.7
        factor=min(5,1+(self.combo-1)//3)
        score=factor*(1+5*fruit+10*perfect+3*final)
        self.flash=.72
        title='ИДЕАЛЬНО' if perfect else 'ЗОЛОТО' if fruit>=5 else 'КРИТ!' if final else 'КОМБО'
        self.label=f'{title}  ×{factor}   +{score}'
        return score
