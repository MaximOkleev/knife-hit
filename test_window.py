import os
import subprocess
import sys
import unittest


class WindowTests(unittest.TestCase):
    def test_fixed_window(self):
        script="""
from pathlib import Path
import tempfile
with tempfile.TemporaryDirectory() as folder:
    src=Path('main.py').read_text(encoding='utf8')
    __file__=str(Path(folder)/'main.py')
    init,body=src.split('while running:')
    exec(init)
    frame=compile('if True:'+body.split('\\npersist()\\np.quit()')[0],'frame','exec')
    for event in (p.event.Event(p.KEYDOWN,key=p.K_F11),
                  p.event.Event(p.MOUSEBUTTONDOWN,button=1,pos=views.LINKS[2].center),
                  p.event.Event(p.KEYDOWN,key=p.K_F11)):
        p.event.post(event)
        exec(frame)
        assert p.display.get_window_size()==(480,760)
        assert not screen.get_flags() & p.FULLSCREEN
    assert state=='settings'
    p.quit()
"""
        subprocess.run([sys.executable,'-c',script],check=True,
                       env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy'))
