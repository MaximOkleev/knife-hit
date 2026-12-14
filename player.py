"""Persistent player data and the local calendar."""
import json
import random
from datetime import date
from pathlib import Path
import threading
import os
import urllib.request
import re

import time
from datetime import datetime
from urllib.parse import urlsplit
from urllib.error import HTTPError

VERSION='1.6.0'
RELEASES='https://github.com/MaximOkleev/knife-hit/releases'
LATEST=RELEASES+'/latest'
API='https://api.github.com/repos/MaximOkleev/knife-hit/releases/latest'
update='Проверка…'
last_success=''
new_version=None

def version_key(tag):
    return tuple(map(int,tag.split('.')))

def latest_tag():
    headers={'User-Agent':'KnifeHit/'+VERSION,'Cache-Control':'no-cache, no-store','Pragma':'no-cache'}
    nonce=str(time.time_ns())
    limited=False
    versions=[]
    def query(url):
        nonlocal limited
        try:
            request=urllib.request.Request(url+'?check='+nonce,headers=headers)
            try:
                with urllib.request.urlopen(request,timeout=14) as res:
                    result=res.geturl() if url==LATEST else res.read(256000)
            except FileNotFoundError:
                if os.name!='nt': raise
                from winupdates import fetch
                result=fetch(request.full_url,headers['User-Agent'],url==LATEST)
            if url==LATEST:
                tag=urlsplit(result).path.rstrip('/').split('/releases/tag/')[-1]
            else:
                tag=json.loads(result)['tag_name']
            if isinstance(tag,str) and re.fullmatch(r'v?[0-9]{1,6}[.][0-9]{1,6}[.][0-9]{1,6}',tag):
                versions.append(tag.lstrip('v'))
        except HTTPError as error:
            limited |= error.code==429 or (error.code==403 and
                (error.headers.get('X-RateLimit-Remaining')=='0' or 'rate limit' in str(error.reason).lower()))
        except (OSError,ValueError,TypeError,KeyError):
            return
    workers=[threading.Thread(target=query,args=(u,),daemon=True) for u in (LATEST,API)]
    for thread in workers: thread.start()
    for thread in workers: thread.join()
    if versions: return max(versions,key=version_key)
    if limited: raise RuntimeError('Лимит GitHub. Повторите позже')
    raise RuntimeError('Не удалось проверить версию')

def download_url():
    if new_version:
        return f'{RELEASES}/download/v{new_version}/KnifeHit-{new_version}.exe'

def check_version():
    global update,last_success,new_version
    try:
        tag=latest_tag()
        newer=version_key(tag)>version_key(VERSION)
        new_version=tag if newer else None
        update='Доступна '+tag if new_version else 'Последний релиз: '+tag
        last_success=datetime.now().strftime('%d.%m.%Y %H:%M')
    except RuntimeError as err:
        update=str(err)

_worker=None
def check_async():
    global update,_worker
    if _worker and _worker.is_alive(): return
    update='Проверка…'
    _worker=threading.Thread(target=check_version,daemon=True)
    _worker.start()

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
        self.music=data.setdefault('music',16)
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
