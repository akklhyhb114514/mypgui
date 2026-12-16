# 注意：这不是一个完整的图像处理模块，而是一个用于在屏幕上显示图像的组件
import pygame

import mypgui


class Image(mypgui.ui_base.uiBase):

    def __init__(self, pos, image, size=None, scale=(1.0, 1.0), layer=0, tag='', doDisplayUpdate=True,
                 parent=None):
        """
        单张图片
        :param pos: (x:int|str(mid表示居中;right表示右边;left表示左边),
                     y:int|str(mid表示居中;bottom表示底部;top表示顶部))
        :param image: 可以是pygame.Surface或路径
        :param size: 图片显示尺寸，None 表示根据原图和 scale 计算
        :param scale: 缩放大小
        :param layer: 图片绘制顺序
        :param tag: str
        :param doDisplayUpdate: 绘制图片后是否立即更新显示区域
        """
        mypgui.ui_base.uiBase.__init__(self, pos, size, layer, tag, parent=parent,
                                       doDisplayUpdate=doDisplayUpdate, do_ready=False)
        self.scale = scale
        self._auto_size = size is None
        self._source_image = None
        if image is None:
            self.image = image
            self.hide()
        else:
            self.update_image(image)
        self.type = 'mypgui.image'

    def _get_image_size(self):
        if self._source_image is not None:
            return self._source_image.get_size()
        return super()._get_image_size()

    def update_image(self, image):
        if image is None:
            self._source_image = None
            self.image = None
            self.hide()
            return
        if type(image) is str:
            self._source_image = pygame.image.load(image).convert_alpha()
        else:
            self._source_image = image
        if self._auto_size:
            width, height = self._source_image.get_size()
            self.str_size = (round(width * self.scale[0]), round(height * self.scale[1]))
        self.update_size()
        self.image = pygame.transform.scale(self._source_image, self.size)
        if not self._is_ready:
            self._ready()
        else:
            self.rect.size = self.size
            self.update_position()
        self.show()

    def set_size(self, size, screen=None):
        self.str_size = size
        self.update_size(screen)
        if self._source_image is not None:
            self.image = pygame.transform.scale(self._source_image, self.size)
        self.rect.size = self.size
        self.update_position(screen)

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        if self._source_image is not None:
            self.image = pygame.transform.scale(self._source_image, self.size)
        self.rect.size = self.size
        self.update_position(screen)

    def update(self, screen, *args, **kwargs):
        if not self._hide and self.image is not None:
            self.draw(screen)


class imageGroup:  # 将很多图片放在一起形成大图片

    def __init__(self):
        pass

if __name__ == '__main__':
    def test_image():
        screen = pygame.display.set_mode((200, 200), flags=pygame.RESIZABLE)
        image = pygame.Surface((100, 100))
        image.fill(mypgui.colors.white)
        img = Image(('mid', 'mid'), size=('img', 'img'), image=image)
        while 1:
            mypgui.event.update_event()
            if mypgui.event.has_event(pygame.QUIT):
                pygame.quit()
            img.update(screen)
            pygame.display.flip()

    test_image()

