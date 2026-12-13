import unittest
from shop import Wallet, BONUS, DAILY, CARDS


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
        self.assertFalse(w.click(CARDS[1].center, 0))
        for expected in [4, -1, 4]:
            w.click(CARDS[4].center, 0)
            self.assertEqual(w.active[2], expected)
            self.assertEqual(w.credit, 0)

    def test_balance(self):
        w = Wallet({})
        self.assertTrue(w.spend(15, 15))
        self.assertFalse(w.spend(15, 15))
        self.assertEqual(Wallet(w.save()).credit, -15)
