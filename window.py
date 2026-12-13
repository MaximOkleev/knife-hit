"""Software presentation with a fixed logical canvas and centered viewport."""
import pygame as p

SIZE=(480,760)


def viewport(size):
    return p.Rect((0,0),SIZE).fit(p.Rect((0,0),size))


def logical(pos,rect):
    if not rect.collidepoint(pos):
        return (-1,-1)
    return ((pos[0]-rect.x)*SIZE[0]//rect.w,
            (pos[1]-rect.y)*SIZE[1]//rect.h)


def mouse():
    return logical(p.mouse.get_pos(),viewport(p.display.get_window_size()))


class Window:
    def __init__(self):
        self.target=p.display.set_mode(SIZE)
        self.canvas=p.Surface(SIZE).convert()
        self.full=False
        self.scaled=None

    def toggle(self):
        requested=not self.full
        try:
            if requested:
                target=p.display.set_mode((0,0),p.FULLSCREEN)
            else:
                target=p.display.set_mode(SIZE)
        except p.error:
            # SDL may have invalidated the previous surface during the switch.
            target=p.display.set_mode(SIZE)
            requested=False
        self.target=target
        self.full=requested
        self.scaled=None

    def present(self):
        rect=viewport(self.target.get_size())
        if self.full:
            self.target.fill('black')
        if rect.size==SIZE:
            image=self.canvas
        else:
            if self.scaled is None or self.scaled.get_size()!=rect.size:
                self.scaled=p.Surface(rect.size).convert(self.canvas)
            image=p.transform.smoothscale(self.canvas,rect.size,self.scaled)
        self.target.blit(image,rect)
        p.display.flip()
