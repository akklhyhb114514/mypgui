# 这段代码定义了一个名为 Gif 的类，它是基于 pygame.sprite.Sprite 类的。该类可以播放 GIF 图像，并支持循环播放、逐帧播放和回放等功能。
# v2.0
import time

import pygame


class Gif(pygame.sprite.Sprite):  # 一坨答辩

    def __init__(self, image, rect, tot_time=1, model='recycle', doDisplayUpdate=True):
        """
        :param image: GIF 图片路径或包含动画帧的 pygame.Surface
        :param rect: 单帧尺寸 (宽, 高)
        :param tot_time: 单位：秒（播放完动画的时间）
        :param model: 播放模式
        :param doDisplayUpdate: 绘制后是否立即刷新显示区域
        """
        self.doDisplayUpdate = doDisplayUpdate
        pygame.sprite.Sprite.__init__(self)
        if type(image) is str:
            self.image_bg = pygame.image.load(image).convert_alpha()
        else:
            self.image_bg = image
        self.bg_rect = self.image_bg.get_rect()
        if rect[0] <= 0 or rect[1] <= 0:
            raise ValueError('Gif frame size must be positive')
        columns = self.bg_rect.width // rect[0]
        rows = self.bg_rect.height // rect[1]
        self.tot_f = max(1, columns * rows)
        self.image = None  # 初始化为 None
        self.rect = pygame.Rect(0, 0, rect[0], rect[1])  # 直接初始化 rect
        self.i_rect = rect
        self.index = 0
        self.l = max(1, columns)
        self.tot_time = tot_time
        self.spare_time = self.tot_time / self.tot_f
        self._stop = True
        self.model = model
        self.last_time = time.monotonic()
        self._set_current_image()

    def _set_current_image(self):
        self.image = self.image_bg.subsurface(
            pygame.Rect(self.i_rect[0] * (self.index % self.l),
                        self.i_rect[1] * (self.index // self.l),
                        self.i_rect[0], self.i_rect[1]))

    def draw(self, screen):
        if self.image is not None:
            draw_rect = screen.blit(self.image, self.rect)
            if self.doDisplayUpdate and screen is pygame.display.get_surface():
                pygame.display.update(draw_rect)

    def update(self, screen=None, mouse=None, *args, **kwargs):
        if not self._stop and self.spare_time > 0:
            now_time = time.monotonic()
            d = int((now_time - self.last_time) // self.spare_time)
            if d >= 1:
                self.next(d)
        if screen is not None:
            self.draw(screen)

    def next(self, d=1):
        if self.spare_time <= 0:
            return
        if self.index + d < self.tot_f:
            self.last_time += d * self.spare_time
            self.index += d
        else:
            if self.model == 'recycle':
                self.index = (self.index + d) % self.tot_f
                self.last_time = time.monotonic()
            else:
                self.index = self.tot_f - 1
                self._stop = True
                self.kill()
        self._set_current_image()

    def set_index(self, index):
        self.index = max(0, min(self.tot_f - 1, index))
        self._set_current_image()
        self.last_time = time.monotonic()

    def set_fps(self, fps):
        if fps <= 0:
            raise ValueError('fps must be greater than 0')
        self.spare_time = 1.0 / fps
        self.tot_time = self.spare_time * self.tot_f
        self.last_time = time.monotonic()

    def get_fps(self):
        return 1.0 / self.spare_time if self.spare_time > 0 else 0

    def reset(self):
        self.index = 0
        self._set_current_image()
        self.last_time = time.monotonic()

    def play(self):
        self._stop = False
        self.last_time = time.monotonic()

    def stop(self):
        self._stop = True
