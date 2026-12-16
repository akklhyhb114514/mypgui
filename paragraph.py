import pygame

from mypgui import string_image
from mypgui import ui_base
from mypgui import ui_group


class paragraphGroup(ui_group.uiGroup):
    def __init__(self, zoom=0, tag=''):
        """
        初始化 ParagraphGroup 类
        """
        ui_group.uiGroup.__init__(self, zoom, tag)  # 存储所有 Paragraph 对象
        self.type = 'mypgui.paragraph_group'

    def update(self, screen, *args, **kwargs):
        """
        更新所有 Paragraph 的状态
        :param screen: Pygame 的屏幕对象
        """
        display_surface = pygame.display.get_surface()
        batch_display = display_surface is not None and screen is display_surface
        dirty_rect = None
        for paragraph in list(self.son_list):
            display_update = paragraph.doDisplayUpdate
            if batch_display:
                paragraph.doDisplayUpdate = False
            paragraph.update(screen)
            if batch_display:
                paragraph.doDisplayUpdate = display_update
                if display_update and not paragraph._hide:
                    paragraph_rect = paragraph.rect.move(paragraph.draw_delta)
                    dirty_rect = paragraph_rect.copy() if dirty_rect is None else dirty_rect.union(paragraph_rect)
        if dirty_rect is not None:
            pygame.display.update(dirty_rect)


class Paragraph(ui_base.uiBase):
    def __init__(self, paragraph_group, text, pos, bg_color=(0, 0, 0, 0), align='left', tag='', zoom=0,
                 doDisplayUpdate=True, parent=None):
        """
        初始化 Paragraph 类
        区别于Label，Paragraph可以显示多行文本
        :param paragraph_group: 所属段落组
        :param text: 显示的文本(文本格式满足string_solve.py中的格式)
        :param pos: 标签的位置 (x, y)
        :param bg_color: 背景颜色，默认为 透明
        :param align: 文本对齐方式，默认为 'left'（左对齐）, 'center'（居中）, right'（右对齐）
        :param tag: 段落的字符串标识
        :param zoom: 段落绘制顺序
        :param doDisplayUpdate: 绘制段落后是否立即更新显示区域
        :param parent: 父级组件
        """
        ui_base.uiBase.__init__(self, pos, layer=zoom, tag=tag, parent=parent,
                                doDisplayUpdate=doDisplayUpdate, do_ready=False)
        self.text = text
        self.bg_color = bg_color
        self.align = align
        self.type = 'mypgui.paragraph'
        self.group = paragraph_group
        self.pos_number = (0, 0)
        if self.group:
            paragraph_group.add(self)
        self.update_text(self.text)

    def _ready(self):
        super()._ready()
        if getattr(self, 'image', None) is not None:
            self.update_paragraph_position()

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

    def update_text(self, text):
        """
        更新文本内容
        :param text: 新的文本内容
        """
        self.text = text
        self.image = string_image.create_paragraph(self.text, self.bg_color)[0]
        self.size = self.image.get_size()
        self.str_size = self.size
        if self._is_ready:
            self.rect.size = self.size
            self.update_paragraph_position()
        else:
            self._ready()

    def set_align(self, align):
        self.align = align
        self.update_paragraph_position()

    def update_paragraph_position(self, screen=None):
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
        self.update_paragraph_position(screen)

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self.rect.size = self.size
        self.update_paragraph_position(screen)

    def update(self, screen, *args, **kwargs):
        if not self._hide:
            self.draw(screen)
