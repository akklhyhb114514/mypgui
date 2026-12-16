# 一些调试工具
import time

import pygame

from . import event


class MousePointer:

    def __init__(self):
        pass

    @staticmethod
    def update():
        if pygame.MOUSEBUTTONDOWN in event.current_event:
            print(pygame.mouse.get_pos())


class ImageViewer:

    def __init__(self, image, info='', bg_color=(255, 255, 255)):
        """
        :param image: 要显示的 pygame.Surface
        :param info: 窗口标题文字
        :param bg_color: 查看窗口背景颜色
        """
        self.image = image
        self.info = info
        self.rect = image.get_rect()
        self.bg_color = bg_color

    def run(self):
        window = pygame.display.set_mode(self.rect.size)
        window.fill(self.bg_color)
        pygame.display.set_caption(self.info)
        window.blit(self.image, (0, 0))
        running = True
        while running:
            event.update_event()
            for e in event.get_event():
                if e == pygame.QUIT:
                    running = False
                elif e == pygame.MOUSEBUTTONDOWN:
                    running = False
            pygame.display.update()


def view_image(image, info='', bg_color=(255, 255, 255)):
    viewer = ImageViewer(image, info, bg_color)
    viewer.run()


def timer(func, times=1, *args, **kwargs):
    r = []
    time1 = time.time()
    for i in range(times):
        r.append(func(*args, **kwargs))
    time2 = time.time()
    print(f'共用时：{(time2 - time1) * 1000}ms，执行结果：{r}')
    return r
