import unittest
from shop import Wallet, BONUS, DAILY, ITEMS, TABS, CATEGORIES, KNIVES


class ShopTests(unittest.TestCase):
    def test_migration(self):
        w = Wallet({})
        self.assertTrue(w.grant({0, 3}))
        restored = Wallet(w.save())
        self.assertFalse(restored.grant({0, 3}))
        restored.grant(set(range(8)))
        self.assertEqual(restored.credit, sum(BONUS))

    def test_daily_and_trail(self):
        w = Wallet({})
        self.assertTrue(w.click(DAILY.center, 0))
        w = Wallet(w.save())
        self.assertFalse(w.click(DAILY.center, 0))
        expensive = next(r for key, r in w.entries() if ITEMS[key][2] > 10)
        self.assertFalse(w.click(expensive.center, 0))
        w.click(TABS[2].center, 0)
        comet = next(r for key, r in w.entries() if key == 4)
        for expected in [4, -1, 4]:
            w.click(comet.center, 0)
            self.assertEqual(w.active[2], expected)
            self.assertEqual(w.credit, 0)

    def test_balance(self):
        w = Wallet({})
        self.assertTrue(w.spend(15, 15))
        self.assertFalse(w.spend(15, 15))
        self.assertEqual(Wallet(w.save()).credit, -15)

    def test_catalog(self):
        self.assertEqual(list(map(len, CATEGORIES)), [48, 30, 12])
        wallet = Wallet({})
        for category, keys in enumerate(CATEGORIES):
            wallet.click(TABS[category].center, 0)
            seen = []
            for _ in range(wallet.count()):
                for key, rect in wallet.entries():
                    seen.append(key)
                    self.assertTrue(wallet.click(rect.center, 100000))
                    self.assertEqual(wallet.active[category], key)
                wallet.turn(1)
            self.assertEqual(keys, seen)
        self.assertEqual(len(Wallet(wallet.save()).owned), 90)

    def test_legacy_keys(self):
        wallet = Wallet(dict(owned=list(range(6)), active=[1, 3, 5]))
        self.assertEqual(KNIVES[wallet.active[0]], 22)
        self.assertEqual([ITEMS[k][2] for k in range(6)], [45, 85, 25, 40, 10, 20])
