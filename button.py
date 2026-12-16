# 最好最全的button模块
# 当前此button模块逻辑处理方法已老旧，维护性较差，但优化更好
# 是否进行改进仍在斟酌中
# (以上是屁话)
# 当前已优化
# v4.1 for 五子棋2.0 2025/7/14

# 这段代码定义了一个 Button 类，用于在屏幕上显示一个可点击的按钮。
import pygame

from mypgui import event
from mypgui import paragraph
from mypgui import surface
from mypgui import ui_base
from mypgui import ui_group, colors


class buttonGroup(ui_group.uiGroup):
    # 定义一个列表，用于存储所有创建的 Button 对象

    def __init__(self, zoom=0, tag=''):
        """
        :param zoom: 按钮组的绘制顺序
        :param tag: 按钮组的字符串标识
        """
        ui_group.uiGroup.__init__(self, zoom, tag)
        self.type = 'mypgui.button_group'

    def del_all(self):  # 结束程序前应调用此函数以释放内存
        self.destroy_all()

    def update(self, screen, mouse, *args, **kwargs):
        # 遍历所有事件，并检查是否有鼠标按钮被按下
        display_surface = pygame.display.get_surface()
        batch_display = display_surface is not None and screen is display_surface
        dirty_rect = None
        if event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down():
            for but in reversed(list(self.son_list)):
                if not but._hide and but._enable and but.is_clicked(mouse):
                    event.set_mouse_target(but, but.layer)
                    break
        for but in list(self.son_list):
            # 组统一合成 dirty rect，避免每个按钮分别刷新屏幕。
            display_update = but.doDisplayUpdate
            if batch_display:
                but.doDisplayUpdate = False
            but.update(screen, mouse)
            if batch_display:
                but.doDisplayUpdate = display_update
                if display_update and not but._hide:
                    button_rect = but.rect.move(but.draw_delta)
                    dirty_rect = button_rect.copy() if dirty_rect is None else dirty_rect.union(button_rect)
        if dirty_rect is not None:
            pygame.display.update(dirty_rect)

    def draw(self, screen):
        for button in list(self.son_list):
            button.draw(screen)

    def getClick(self, mouse):
        b = []
        for but in list(self.son_list):
            if not but._hide and but._enable and but.is_clicked(mouse):
                b.append(but)
        return b

    def create_button(self, *args, **kwargs):
        return Button(self, *args, **kwargs)


class Button(ui_base.uiBase):
    # 定义 Button 类

    def __init__(self, button_group, pos, size, bg_color=colors.windows_button_bg, text='', align='center', image=None,
                 tag='', layer=0, depth=0.8, doDisplayUpdate=True, buttonVoice=None,
                 image_border=1, deep_color=(128, 128, 128), parent=None):
        '''
        :param pos: (x:int|str(mid表示居中;right表示右边;left表示左边),
                     y:int|str(mid表示居中;buttom表示底部;top表示顶部))
        :param size: (width:int|str(img表示图片宽度),
                      height:int|str(img表示图片高度))
                      image自动匹配size
                      若size为('img', 'img')则为指针直接指向image（可节省内存，并方便统一管理）
        :param bg_color: (r:int, g:int, b:int, a:int)
        :param text: 按钮显示文本
        :param align: 文本对齐方式
        :param image: pygame.Surface 或图片路径
        :param tag: str
        :param color_key: 透明色键
        :param layer: 按钮绘制顺序
        :param depth: 按钮点击后的颜色加深程度（不改变字体）
        :param doDisplayUpdate: 是否在draw时更新显示
        :param buttonVoice: 按钮点击时播放的音效
        :param image_border: 图片边框宽度
        :param deep_color: 鼠标在按钮上时的偏色滤镜
        :return:
        '''
        # 如果提供了图片，则加载图片并将其缩放到指定的大小
        
        # 先调用父类构造，拿到解析完成的绝对像素size
        ui_base.uiBase.__init__(self, pos, size, layer, tag=tag, parent=parent,
                                doDisplayUpdate=doDisplayUpdate, do_ready=False)
        self.image_border = image_border
        self.bg_color = bg_color
        if image:
            # 先加载图片
            if type(image) is str:
                # 改用绝对路径加载，避免工作目录坑
                self._origin_bg_image = pygame.image.load(image).convert_alpha()
            else:
                self._origin_bg_image = image.copy()
            self.image = self._origin_bg_image  # 用于 _ready 解析 'img' 尺寸
        else:
            self._origin_bg_image = None
        self._ready()
        self.depth = depth
        self.align = align
        self.paragraph = paragraph.Paragraph(None, text, ('mid', 'mid'), align=align)
        self.text = text
        # 如果提供了文本，则将其绘制到按钮图像中
        self.buttonVoice = buttonVoice
        self.mouse_on = False
        self._enable = True
        self.type = 'mypgui.button'
        # 添加到按钮组中
        self.group = button_group
        if self.group:
            button_group.add(self)
        # self.set_after_clicked = set_after_clicked
        self._on_click_func = None
        self._on_mouse_enter_func = None
        self.is_alive = True
        self.deep_color = deep_color
        self._rebuild_visual()
        self.update_text_position()

    def _paint_background(self):
        self.image.fill((0, 0, 0, 0))
        if self._enable:
            self.image.blit(self.bg_image, (0, 0))
            return
        if getattr(self, '_disabled_bg_for', None) is not self.bg_image:
            self._disabled_bg = surface.deeper_surface(self.bg_image.copy(), 0.5)
            self._disabled_bg_for = self.bg_image
        self.image.blit(self._disabled_bg, (0, 0))

    def _rebuild_visual(self):
        self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
        self.rect.size = self.size
        if self._origin_bg_image is not None:
            self.bg_image = surface.scale_surface_border(self._origin_bg_image, self.size, self.image_border)
        else:
            self.bg_image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
            self.bg_image.fill(self.bg_color)
        self._disabled_bg_for = None
        self._paint_background()

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self._rebuild_visual()
        self.update_text_position()
        self.update_position(screen)
        self.mouse_on = False

    def update_text(self, text):
        self.text = text
        self.paragraph.update_text(self.text)
        self._paint_background()
        self.update_text_position()
        if not self._hide and self._enable:
            if self.mouse_on:
                self.image = surface.deeper_surface(self.image.copy(), self.depth)

    def set_size(self, size, screen=None):
        self.str_size = size
        self.update_size(screen)
        self._rebuild_visual()
        self.update_text_position()
        self.update_position(screen)
        self.mouse_on = False

    def update_text_position(self):
        if self.align == 'center':
            x = 'mid'
        elif self.align == 'right':
            x = 'right'
        elif self.align == 'left':
            x = 'left'
        else:
            raise ValueError('align must be center/right/left')
        self.paragraph.pos = (x, 'mid')
        self.paragraph.update_position(self.image)
        self.paragraph.update(self.image)

    # 更新按钮状态
    def update(self, screen, mouse, *args, **kwargs):
        # 如果鼠标指针在按钮上，则更改按钮状态
        if not self._hide:
            if self._enable:
                if (event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down() and
                        (not event.has_mouse_target() or event.is_mouse_target(self)) and
                        self.is_clicked(mouse)):
                    self.click()
                    if self._destroyed or self._hide:
                        return
                if self.is_clicked(mouse):
                    if not self.mouse_on:
                        self.mouse_on = True
                        self._paint_background()
                        self.paragraph.update(self.image)
                        self.image = surface.deeper_surface(self.image.copy(), self.depth)
                        if self._on_mouse_enter_func:
                            self._on_mouse_enter_func()
                else:
                    if self.mouse_on:
                        self.mouse_on = False
                        self._paint_background()
                        self.paragraph.update(self.image)
            elif self.mouse_on:
                self.mouse_on = False
                self._paint_background()
                self.paragraph.update(self.image)
            # 绘制按钮
            self.draw(screen)

    def is_clicked(self, mouse):
        # 如果鼠标指针的位置在按钮的范围内，则认为鼠标点击了按钮
        return self.is_mouse_in(mouse)

    def click(self):
        if self._on_click_func:
            if self.buttonVoice:
                self.buttonVoice.play()
            self._on_click_func()

    def command(self, *args, **kwargs):
        # 使用装饰器修饰此函数
        def decorator(func):
            self._on_click_func = func
            return func

        return decorator

    def when_mouse_enter(self):
        # 提供事件监听函数
        def decorator(func):
            self._on_mouse_enter_func = func
            return func
        return decorator

    def delete(self):
        return self.destroy()

    def enable(self):
        """
        使按钮可用（只会更改颜色，并不会隐藏）
        :return:
        """
        if not self._enable:
            self._enable = True
            self._paint_background()
            self.paragraph.update(self.image)

    def disable(self):
        if self._enable:
            self._enable = False
            self._paint_background()
            self.paragraph.update(self.image)
            self.mouse_on = False
