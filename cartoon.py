import pygame

from mypgui import colors
from mypgui import event
from mypgui import ui_base


class Flash(ui_base.uiBase):

    def __init__(self, pos, size, color, speed=100, replay_time=1, layer=0, tag='', k=0.05):
        """
        :param pos: 闪烁区域位置
        :param size: 闪烁区域尺寸
        :param color: 闪烁颜色
        :param speed: 闪烁动画速度
        :param replay_time: 动画重复次数
        :param layer: 组件绘制顺序
        :param tag: 组件的字符串标识
        :param k: 闪烁强度变化系数
        """
        ui_base.uiBase.__init__(self, pos, size, layer=layer, tag=tag)
        self.color = color
        self.speed = speed
        self.image = pygame.surface.Surface(self.size, pygame.SRCALPHA).convert_alpha()
        self._ready()
        self.index = 0
        self.replay_time = replay_time
        self.played_time = 0
        self.running = False
        self.k = k

    def reset(self):
        self.index = 0
        self.played_time = 0
        self.running = False

    def stop(self):
        self.running = False

    def play(self):
        self.running = True
        self.index = 0

    def update(self, screen, mouse=None, *args, **kwargs):
        if self.running:
            if self.index < self.speed:
                self.index += 1
                t = self.k * abs(self.index - self.speed // 2)
                self.image.fill((
                    min(255, int(self.color[0] * t)),
                    min(255, int(self.color[1] * t)),
                    min(255, int(self.color[2] * t)),
                    min(255, int(255 * t))
                ))
                self.draw(screen)
            else:
                self.index = 0
                if self.played_time < self.replay_time - 1:
                    self.played_time += 1
                else:
                    self.played_time = 0
                    self.stop()


def test_flash():
    screen = pygame.display.set_mode((100, 100))
    f = Flash((0, 0), (100, 100), color=colors.red)
    f.play()
    c = pygame.time.Clock()
    while True:
        event.update_event()
        for e in event.current_event:
            if e == pygame.QUIT:
                pygame.quit()
                exit()
        f.update(screen)
        pygame.display.update()
        c.tick(60)


if __name__ == '__main__':
    test_flash()
