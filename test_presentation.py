import os
import unittest
os.environ['SDL_AUDIODRIVER']='dummy'
import pygame as p
import collection as art
import soundscape as mix


class PresentationTests(unittest.TestCase):
    def test_art(self):
        self.assertEqual(len(art.DESIGNS),47)
        self.assertEqual(len({p.image.tobytes(art.sprite(i),'RGBA') for i in art.DESIGNS}),47)
        screen=p.Surface((480,760))
        for i in range(len(art.styles)):
            art.draw(screen,i,(240,200),-55,.82)
            art.draw(screen,i,(240,200),-25,3)

    def test_loop_and_mute(self):
        p.mixer.init(32000,-16,2,512)
        self.addCleanup(p.mixer.quit)
        mix.init()
        lengths=[channel.get_sound().get_length() for channel in mix.music]
        self.assertEqual(len(lengths),3)
        self.assertEqual(len(set(lengths)),1)
        self.assertAlmostEqual(lengths[0],127.41,places=2)
        self.assertTrue(all(mix.clips.values()))
        mix.update(1,'play',2,1,16,False)
        self.assertTrue(all(c.get_volume()>0 for c in mix.music))
        mix.update(.1,'play',2,1,16,True)
        self.assertTrue(all(c.get_volume()==0 for c in mix.music))
