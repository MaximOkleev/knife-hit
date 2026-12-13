import unittest

from medals import Medals


class AchievementTests(unittest.TestCase):
    def test_import_old_progress(self):
        medals = Medals({})
        medals.sync(50, 1000, 6, 19, initial=True)
        self.assertEqual(medals.completed, {0, 6, 7})
        self.assertEqual(medals.stats['bosses'], 6)
        self.assertFalse(medals.pending)

    def test_repeat_victories_and_reload(self):
        medals = Medals({})
        medals.sync(5, 0, 1, 5, initial=True)
        for _ in range(9):
            medals.finish(4, 0)
        restored = Medals(medals.stats)
        restored.sync(5, 0, 1, 5, initial=True)
        self.assertIn(3, restored.completed)
        self.assertNotIn(4, restored.completed)

    def test_streak_and_time_limit(self):
        medals = Medals({})
        for apple in [True, True, False, True, True]:
            medals.hit(apple)
        medals.finish(3.01, None)
        medals.sync(1, 4, 0, 2)
        self.assertEqual(medals.pending, [0])
        medals.hit(True)
        medals.finish(3, None)
        for _ in range(2):
            medals.sync(2, 5, 0, 2)
        self.assertEqual(medals.pending, [0, 1, 2])
