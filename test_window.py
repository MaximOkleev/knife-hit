import unittest
from unittest.mock import patch
import pygame as p
import window


class DisplayTests(unittest.TestCase):
    def test_letterbox(self):
        for size in [(1920,1080),(2560,1440),(600,950),(480,760),(480,1000),(800,600)]:
            r=window.viewport(size)
            self.assertTrue(p.Rect((0,0),size).contains(r))
            self.assertEqual(window.logical(r.topleft,r),(0,0))
            self.assertEqual(window.logical((r.x-1,r.y),r),(-1,-1))
            self.assertEqual(window.logical(r.bottomright,r),(-1,-1))
            for x,y in [(240,297),(240,580),(240,699)]:
                q=(r.x+round(x*r.w/480),r.y+round(y*r.h/760))
                self.assertLessEqual(max(abs(a-b) for a,b in zip(window.logical(q,r),(x,y))),1)

    def test_failed_switch(self):
        w=window.Window.__new__(window.Window)
        w.full=False
        surface=p.Surface(window.SIZE)
        with patch.object(p.display,'set_mode',side_effect=[p.error('failed to create renderer'),surface]):
            w.toggle()
        self.assertFalse(w.full)
        self.assertIs(w.target,surface)
