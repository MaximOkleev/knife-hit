import tempfile
import unittest
from pathlib import Path
import player
import shop
import bosses
import effects
import collection as art


class SeasonTests(unittest.TestCase):
    def test_scoring(self):
        c=player.Chain()
        self.assertEqual(c.hit(True,5,False),36)
        for _ in range(4): c.hit(False,0,False)
        self.assertGreater(c.slow,0)
        c.tick(2)
        self.assertEqual((c.combo,c.slow),(0,0))
        self.assertEqual(c.hit(False,0,True),4)

    def test_streak(self):
        p=player.Player({})
        day=p.data['day']
        w=shop.Wallet({})
        for i in range(7):
            p.refresh(day+i)
            rank,_=p.open(w,shop.ITEMS)
            self.assertIsNone(p.open(w,shop.ITEMS))
        self.assertEqual(rank,3)
        p.refresh(day+8)
        self.assertEqual(p.data['days'],1)
        w.owned=set(range(len(shop.ITEMS)))
        p.open(w,shop.ITEMS)
        self.assertGreater(w.credit,0)

    def test_quests(self):
        p=player.Player({})
        w=shop.Wallet({})
        for i in p.data['quests']:
            self.assertFalse(p.claim(i,w))
            _,key,n=player.QUESTS[i]
            p.add(key,n)
            self.assertTrue(p.claim(i,w))
            self.assertFalse(p.claim(i,w))
        self.assertEqual(w.credit,45)

    def test_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'collection.json'
            player.write(f,dict(cleared=8))
            player.write(f,dict(cleared=9))
            f.write_text('{')
            self.assertEqual(player.read(f),dict(cleared=8))

    def test_boss_mapping(self):
        self.assertEqual(len(set(art.BOSS_IDS)),17)
        for i,ident in enumerate(art.BOSS_IDS):
            self.assertEqual(effects.boss(art.styles[ident][1]),i)
            effects.disc(i)
            effects.motion(i,1,3,True)
        self.assertNotEqual(bosses.hazards(9,1),bosses.hazards(9,2))

    def test_store_filters(self):
        w=shop.Wallet({})
        w.tier=5
        self.assertTrue(w.filtered())
        for i in w.filtered():
            self.assertEqual(art.RARITY[shop.KNIVES[i]],5)
        w.price=0
        self.assertFalse(w.filtered())
        w.turn(1)
        self.assertEqual(w.page,0)
