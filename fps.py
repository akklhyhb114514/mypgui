import time

import pygame

from mypgui import label


class Fps:
    """
    本模块可以处理fps
    例:
    def main():
        fps = Fps(pos, max_fps)  # 初始化
        while True:
            fps.update(screen)
            Here are codes...

    if __name__ == '__main__':
        main()
    """

    def __init__(self, pos, max_fps, show=True, bg=(0, 0, 0, 0)):
        """

        :param pos: 标签位置，x 可为 left/right，y 可为 top/bottom
        :param max_fps: 最大帧率
        :param show: 是否显示 FPS 标签
        :param bg: FPS 标签背景颜色
        """
        # 初始化
        self.i = 0
        self.FPS = 0
        self.s = time.monotonic()
        self.lab = label.Label(None, '', pos, bg, 'right', tag='fps_label')
        self.clock = pygame.time.Clock()
        self.max_fps = max_fps
        self.show = show
        self._last_text = None
        self._last_screen_size = None

    def fps(self):
        # 计算fps
        now = time.monotonic()
        dt = now - self.s
        self.i += 1
        if dt >= 1:
            self.FPS = int(round(self.i / dt))
            self.s = now
            self.i = 0
        return self.FPS

    def update(self, screen, mouse=None, *args, **kwargs):
        value = self.fps()
        if self.show:
            text = str(value)
            screen_size = screen.get_size()
            text_changed = text != self._last_text
            if text_changed:
                self.lab.set_text(text)
                self._last_text = text
            if text_changed or screen_size != self._last_screen_size:
                self.lab.update_position(screen)
                self._last_screen_size = screen_size
            self.lab.update(screen)
        self.clock.tick(self.max_fps)

    def draw(self, screen):
        self.lab.draw(screen)
