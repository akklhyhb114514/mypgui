import pygame

from mypgui import event, ui_base, colors


class constLayer(ui_base.uiBase):

    def __init__(self, pos, size, bg_color=colors.transparent, layer=0, tag='', parent=None,
                 doDisplayUpdate=True):
        '''
        静态的layer类
        :param pos: 图层位置
        :param size: 图层尺寸
        :param bg_color: 图层背景颜色
        :param layer: 图层绘制顺序
        :param tag: 图层的字符串标识
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        '''

        super().__init__(pos, size, layer=layer, tag=tag, parent=parent,
                         doDisplayUpdate=doDisplayUpdate)
        self.image.fill(bg_color)
        self.bg_color = bg_color

        @self.when_resize()
        def f0(screen):
            self.update_size(screen)
            self.rect.size = self.size
            self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
            self.image.fill(self.bg_color)
            self.update_position(screen)


    def update(self, screen, mouse=None, *args, **kwargs):
        '''
        静态layer的update方法，保留 image 中的静态内容
        '''
        self.draw(screen)


class dynamicLayer(constLayer):

    def __init__(self, pos, size, bg_color=colors.transparent, layer=0, tag='', parent=None,
                 doDisplayUpdate=True):
        '''
        动态的layer类
        可写入.update()方法，来实现动态的组件
        :param pos: 图层位置
        :param size: 图层尺寸
        :param bg_color: 图层背景颜色
        :param layer: 图层绘制顺序
        :param tag: 图层的字符串标识
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        '''
        super().__init__(pos, size, bg_color, layer, tag, parent,
                         doDisplayUpdate=doDisplayUpdate)
        self._update_method_func = None
        self.h = 0

    def update_method(self):
        '''
        动态layer的update方法
        传入的decorator函数必须可接收2个值：self.rect, self.h
        '''

        def decorator(func):
            self._update_method_func = func
            return func

        return decorator

    def update(self, screen, mouse=None, *args, **kwargs):
        '''
        动态layer的update方法
        '''
        if self._hide:
            return
        resized = event.has_event(pygame.VIDEORESIZE)
        if resized:
            self._when_window_resize_func(screen)
        if self._update_method_func:
            self.image.fill(self.bg_color)
            self._update_method_func(self.rect, self.h)
            self.h += 1
        if resized:
            previous = self._do_resize
            self._do_resize = False
            self.draw(screen)
            self._do_resize = previous
        else:
            self.draw(screen)


class Layer(dynamicLayer):
    def __init__(self, pos, size, bg_color=colors.transparent, layer=0, tag='', parent=None,
                 doDisplayUpdate=True):
        '''
        
        全能的layer类，不确定时无脑选这个
        可写入.update()方法，来实现动态的组件
        :param pos: 图层位置
        :param size: 图层尺寸
        :param bg_color: 图层背景颜色
        :param layer: 图层绘制顺序
        :param tag: 图层的字符串标识
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        '''
        super().__init__(pos, size, bg_color, layer, tag, parent,
                         doDisplayUpdate=doDisplayUpdate)


if __name__ == '__main__':
    def test_layer():
        from mypgui import event, button, mouse
        import math

        screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption('test for layer')
        const_layer = constLayer((10, 10), (800, 600))
        dynamic_layer = dynamicLayer((0, 0), (800, 600))
        but = button.Button(None, (0, 0), (200, 48), text='测试静态layer', parent=const_layer)
        but2 = button.Button(None, (0, 0), (200, 48), text='测试动态layer', parent=dynamic_layer)
        mouse_ = mouse.Mouse()
        clock = pygame.time.Clock()
        running = True

        @dynamic_layer.update_method()
        def method(rect, h):
            rect.x, rect.y = math.cos(math.radians(h)) * 100 + 400, math.sin(math.radians(h)) * 100 + 300

        while running:
            event.update_event()
            event.handle_exit()
            mouse_.update()
            but.update(const_layer.image, mouse_)
            but2.update(dynamic_layer.image, mouse_)
            const_layer.update(screen)
            dynamic_layer.update(screen)
            clock.tick(60)


    test_layer()
