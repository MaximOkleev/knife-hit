import math
import unittest
import journeys as jr
import collection as art
import shop


class JourneyTests(unittest.TestCase):
    def test_rewards_and_migration(self):
        progress=jr.load({'cleared':200})
        self.assertEqual(progress,[0]*6)
        earned=set()
        guardians=set()
        for w in range(6):
            for level in range(1,41):
                if level%10==0: guardians.add(jr.boss(w,level))
                for j in jr.advance(progress,w,level):
                    earned.add(art.SERIES[w][j])
                self.assertEqual(jr.advance(progress,w,level),[])
                progress=jr.load(dict(journeys=progress))
        self.assertEqual(len(guardians),24)
        self.assertEqual(earned,set(art.SERIES_INFO))
        self.assertEqual(len(earned),30)
        self.assertEqual(sum(progress),240)

    def test_midpoint_prices(self):
        for j,price in enumerate((18,66,201,500,1350)):
            self.assertEqual(shop.BANDS[j][2],price)
            wallet=shop.Wallet({})
            self.assertIsNone(wallet.draw_random(j,price-1))
            self.assertEqual(wallet.credit,0)
            self.assertIsNotNone(wallet.draw_random(j,price))
            self.assertEqual(wallet.credit,-price)

    def test_shop_without_replacement(self):
        wallet=shop.Wallet({'owned':[0,1]})
        self.assertIsNone(wallet.draw_random(0,0))
        seen={21,22}
        for j,(_,_,price) in enumerate(shop.BANDS):
            while wallet.pool(j):
                previous=wallet.credit
                idx=wallet.draw_random(j,50000)
                self.assertEqual(previous-wallet.credit,price)
                self.assertNotIn(idx,seen)
                seen.add(idx)
                wallet=shop.Wallet(wallet.save())
            previous=wallet.credit
            self.assertIsNone(wallet.draw_random(j,50000))
            self.assertEqual(wallet.credit,previous)
        self.assertEqual(seen,set(art.STORE_IDS))

    def test_rotation_leaves_room(self):
        # Greedy landing simulation at 60 FPS with a safety margin.
        for w in range(6):
            for stage in range(1,41):
                left=min(5+stage,10)
                stuck=[1.5*math.pi+i*.35 for i in range(min(stage-1,4))]
                angle=spin=slow=combo=0
                last=-100
                for tick in range(60*90):
                    slow=max(0,slow-1/60)
                    dt=(.53 if slow else 1)/60
                    spin+=dt
                    angle+=jr.motion(w,stage,spin,left)*dt
                    hit=math.pi/2-angle
                    if tick<12 or tick-last<12: continue
                    if any(abs((hit-k+math.pi)%math.tau-math.pi)<.24 for k in stuck): continue
                    stuck.append(hit)
                    combo=combo+1 if tick-last<81 else 1
                    if combo%5==0: slow=1.7
                    last=tick
                    left-=1
                    if not left: break
                self.assertEqual(left,0,(w,stage))
