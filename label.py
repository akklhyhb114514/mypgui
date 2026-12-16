# 最好最全的label模块
# v3.0 for 五子棋2.0 2026/12/16

import pygame

from mypgui import string_image
from mypgui import ui_base
from mypgui import ui_group


class labelGroup(ui_group.uiGroup):
    def __init__(self, zoom=0, tag=''):
        """
        初始化 LabelGroup 类
        :param zoom: 标签组的绘制顺序
        :param tag: 标签组的字符串标识
        """
        ui_group.uiGroup.__init__(self, zoom, tag)  # 存储所有 Label 对象
        self.type = 'mypgui.label_group'

    def update(self, screen, *args, **kwargs):
        """
        更新所有 Label 的状态
        :param screen: Pygame 的屏幕对象
        """
        display_surface = pygame.display.get_surface()
        batch_display = display_surface is not None and screen is display_surface
        dirty_rect = None
        for label in list(self.son_list):
            display_update = label.doDisplayUpdate
            if batch_display:
                label.doDisplayUpdate = False
            label.update(screen)
            if batch_display:
                label.doDisplayUpdate = display_update
                if display_update and not label._hide:
                    label_rect = label.rect.move(label.draw_delta)
                    dirty_rect = label_rect.copy() if dirty_rect is None else dirty_rect.union(label_rect)
        if dirty_rect is not None:
            pygame.display.update(dirty_rect)


class Label(ui_base.uiBase):
    def __init__(self, label_group, text, pos, bg_color=(0, 0, 0, 0), align='center', tag='', layer=0,
                 parent=None):
        """
        初始化 Label 类
        建议优先使用更先进且可显示多行文本的Paragraph类
        :param label_group: 所属标签组
        :param text: 显示的文本(文本格式满足string_solve.py中的格式)
        :param pos: 标签的位置 (x, y)
        :param bg_color: 背景颜色，默认为 透明
        :param align: 文本对齐方式，默认为 'center'（居中）
        :param tag: 标签的字符串标识
        :param layer: 标签绘制顺序
        """
        self.text = text
        self.bg_color = bg_color
        self.align = align
        self.type = 'mypgui.label'
        self.group = label_group
        self.pos_number = (0, 0)
        ui_base.uiBase.__init__(self, pos, layer=layer, tag=tag, parent=parent, do_ready=False)
        if self.group:
            label_group.add(self)
        self.set_text(self.text)

    def _ready(self):
        super()._ready()
        if getattr(self, 'image', None) is not None:
            self.update_label_position()

    def _anchor_position(self, screen=None):
        screen = self._get_layout_surface(screen)
        width, height = screen.get_size()
        x = self._resolve_layout_value(
            self.pos[0],
            {'mid': width / 2, 'right': width, 'left': 0, 'width': width, 'img': self.rect.width}
        )
        y = self._resolve_layout_value(
            self.pos[1],
            {'mid': height / 2, 'bottom': height, 'top': 0, 'height': height, 'img': self.rect.height}
        )
        return x, y

    def set_text(self, text):
        """
        更新文本内容
        :param text: 新的文本内容
        """
        self.text = text
        self.image = string_image.create_line(self.text, self.bg_color)[0]
        self.size = self.image.get_size()
        self.str_size = self.size
        if self._is_ready:
            self.rect.size = self.size
            self.update_label_position()
        else:
            self._ready()

    def set_algin(self, align):
        self.set_align(align)

    def set_align(self, align):
        self.align = align
        self.update_label_position()

    def update_label_position(self, screen=None):
        """
        更新标签的位置
        """
        x, y = self._anchor_position(screen)
        self.pos_number = (x, y)
        if self.align == 'center':
            self.rect.center = (x, y)
        elif self.align == 'left':
            self.rect.topleft = (x, y)
        elif self.align == 'right':
            self.rect.topright = (x, y)
        self._update_real_rect()

    def set_position(self, pos, screen=None):
        self.pos = pos
        self.update_label_position(screen)

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self.rect.size = self.size
        self.update_label_position(screen)

    def update(self, screen, *args, **kwargs):
        if not self._hide:
            self.draw(screen)
