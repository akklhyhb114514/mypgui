import pygame

from mypgui import ui_base, label, string_image, colors, event


class selectRect(ui_base.uiBase):

    def __init__(self, pos, width=24, select_image='●', bg_color=colors.windows_button_bg,
                 wl_color=colors.windows_button_wl, border_radius=7, str_color=colors.blue, select_image_size=14,
                 layer=0, tag='', parent=None):
        """
        :param pos: 选择框位置
        :param width: 选择框边长
        :param select_image: 选中状态图片或字符
        :param bg_color: 选择框背景颜色
        :param wl_color: 选择框边框颜色
        :param border_radius: 边框圆角半径
        :param str_color: 选中字符颜色
        :param select_image_size: 选中字符字号
        :param layer: 组件绘制顺序
        :param tag: 组件的字符串标识
        :param parent: 父级组件
        """
        ui_base.uiBase.__init__(self, pos, (width, width), layer, tag, parent=parent)
        self.select_image = select_image
        self.str_color = str_color
        self.bg_color = bg_color
        self.wl_color = wl_color
        self.border_radius = border_radius
        self.width = width
        self.select_image_size = select_image_size
        self.disabled = False
        self._on_flip_func = None
        if isinstance(self.select_image, str):
            self.select_image = string_image.create_line(
                f' $fmc {self.str_color} $~ {self.width if self.select_image_size is None else self.select_image_size} $str {self.select_image}')[
                0]
        elif not isinstance(self.select_image, pygame.Surface):
            raise ValueError('"select_image" must be a str or pygame.Surface"!')
        self.str_rect = self.select_image.get_rect()
        self.selected = False
        self.image = pygame.Surface((self.width, self.width), pygame.SRCALPHA)
        local_rect = self.image.get_rect()
        self.str_rect.center = local_rect.center
        bounds = self.select_image.get_bounding_rect(min_alpha=1)
        if bounds.width > 0 and bounds.height > 0:
            self.str_rect.x = local_rect.centerx - bounds.centerx
            self.str_rect.y = local_rect.centery - bounds.centery
        radius = max(0, int(self.border_radius))
        pygame.draw.rect(self.image, self.wl_color, local_rect, border_radius=radius)
        pygame.draw.rect(self.image, self.bg_color, (1, 1, max(0, self.width - 2), max(0, self.width - 2)),
                         border_radius=max(0, radius - 1))
        self.rect_image = self.image.copy()
        self.rect.size = (self.width, self.width)
        self.update_position()

    def get_selected(self):
        return self.selected

    def when_flip(self):
        # 提供事件监听函数
        def decorator(func):
            self._on_flip_func = func
            return func

        return decorator

    def flip(self):
        self.selected = not self.selected
        if self.selected:
            self.image.blit(self.select_image, self.str_rect)
        else:
            self.image = self.rect_image.copy()
        if self._on_flip_func:
            self._on_flip_func()

    def update(self, screen, mouse, *args, **kwargs):
        if not self._hide:
            if not self.disabled:
                if event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down() and self.is_mouse_in(mouse):
                    self.flip()
            self.draw(screen)

    def disable(self):
        self.disabled = True

    def enable(self):
        self.disabled = False


class selectButton(ui_base.uiBase):
    SEPARATE_PX = 8

    def __init__(self, pos, width, text, text_model='right', select_image='●', bg_color=colors.windows_button_bg,
                 wl_color=colors.windows_button_wl, border_radius=7, str_color=colors.blue, select_image_size=14,
                 layer=0, tag='', parent=None):
        '''
        :param pos: 选择按钮位置
        :param width: 选择框边长
        :param text: 按钮显示文本
        :param text_model: 文本位于选择框 left 或 right
        :param select_image: str|pygame.Surface
        :param bg_color: 选择框背景颜色
        :param wl_color: 选择框边框颜色
        :param border_radius: 边框圆角半径
        :param str_color: 选中字符颜色
        :param select_image_size: 选中字符字号
        :param layer: 组件绘制顺序
        :param tag: 组件的字符串标识
        :param parent: 父级组件
        '''
        ui_base.uiBase.__init__(self, pos, layer=layer, tag=tag, parent=parent, do_ready=False)
        self.select_rect = selectRect((0, 0), width, select_image, bg_color, wl_color, border_radius, str_color,
                                      select_image_size)
        self.label = label.Label(None, '', (0, 0), align='left')
        self.pos = pos
        self.text_model = text_model
        self._children_parented = False
        self.update_text(text)
        self.label.set_parent(self)
        self.select_rect.set_parent(self)
        self._children_parented = True
        self._layout_children()

    def _sync_geometry(self):
        self.str_size = self.size
        if not self._is_ready:
            self._ready()
        else:
            self.update_size()
            self.rect.size = self.size
            if tuple(self.image.get_size()) != tuple(self.size):
                self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
            self.update_position()

    def _layout_children(self):
        if self.text_model == 'left':
            label_x = 0
            select_x = self.label.rect.width + self.SEPARATE_PX
        elif self.text_model == 'right':
            select_x = 0
            label_x = self.select_rect.width + self.SEPARATE_PX
        else:
            raise ValueError('"text_model" must be "left" or "right"!')
        self.label.set_position((label_x, (self.rect.height - self.label.rect.height) / 2))
        self.select_rect.set_position((select_x, (self.rect.height - self.select_rect.width) / 2))

    def update_text(self, text):
        self.text = text
        self.label.set_text(text)
        self.size = (self.label.rect.width + self.select_rect.width + self.SEPARATE_PX,
                     max(self.label.rect.height, self.select_rect.width))
        self._sync_geometry()
        if self._children_parented:
            self._layout_children()

    def update_text_model(self, text_model):
        if text_model not in ('left', 'right'):
            raise ValueError('"text_model" must be "left" or "right"!')
        self.text_model = text_model
        if self._children_parented:
            self._layout_children()

    def update(self, screen, mouse_, *args, **kwargs):
        if self._hide:
            return
        self.image.fill((0, 0, 0, 0))
        self.label.update(self.image, mouse_)
        self.select_rect.update(self.image, mouse_)
        self.draw(screen)

    def get_selected(self):
        return self.select_rect.get_selected()

    def disable(self):
        '''
        只是能否改变状态，不是变取消
        :return:
        '''
        self.select_rect.disable()

    def enable(self):
        self.select_rect.enable()


class selectGroup(ui_base.uiBase):
    SEPARATE_PX = 8

    def __init__(self, pos, texts: tuple | list, width, towards='y', text_model='right', select_image='●',
                 bg_color=colors.windows_button_bg, wl_color=colors.windows_button_wl, border_radius=7,
                 str_color=colors.blue, select_image_size=14, max_selected=1,
                 layer=0, tag='', parent=None, doDisplayUpdate=True):
        '''
        :param pos: 选择组位置
        :param texts: 选项文本序列
        :param width: 每个选择按钮的宽度
        :param towards: 按钮排列方向，x 为横向，y 为纵向
        :param text_model: 文本位于选择框 left 或 right
        :param select_image: 选中状态图片或字符
        :param bg_color: 选择框背景颜色
        :param wl_color: 选择框边框颜色
        :param border_radius: 边框圆角半径
        :param str_color: 选中字符颜色
        :param select_image_size: 选中字符字号
        :param max_selected: 最多允许选中的数量
        :param layer: 选择组绘制顺序
        :param tag: 选择组的字符串标识
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        '''
        ui_base.uiBase.__init__(self, pos, layer=layer, tag=tag, parent=parent, do_ready=False)
        self.select_buttons = []
        if towards not in ('x', 'y'):
            raise ValueError('"towards" must be "x" or "y"!')
        self.towards = towards
        self.max_selected = max_selected
        self.select_number = 0
        self.texts = texts
        self.p = 0
        for text in self.texts:
            s_b = selectButton((0, 0), width, text, text_model, select_image, bg_color, wl_color, border_radius,
                               str_color, select_image_size)
            self.select_buttons.append(s_b)
        self._relayout()

    def update_size0(self):
        if not self.select_buttons:
            self.size = (0, 0)
            return
        gap = (len(self.select_buttons) - 1) * self.SEPARATE_PX
        if self.towards == 'y':
            self.size = (max(i.size[0] for i in self.select_buttons),
                         sum(i.size[1] for i in self.select_buttons) + gap)
        else:
            self.size = (sum(i.size[0] for i in self.select_buttons) + gap,
                         max(i.size[1] for i in self.select_buttons))

    def _place_buttons(self):
        self.p = 0
        for sb in self.select_buttons:
            if self.towards == 'y':
                sb.set_position((0, self.p))
                self.p += sb.size[1] + self.SEPARATE_PX
            else:
                sb.set_position((self.p, 0))
                self.p += sb.size[0] + self.SEPARATE_PX

    def _relayout(self):
        self.update_size0()
        self.str_size = self.size
        if not self._is_ready:
            self._ready()
        else:
            self.update_size()
            self.rect.size = self.size
            if tuple(self.image.get_size()) != tuple(self.size):
                self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
            self.update_position()
        for sb in self.select_buttons:
            if getattr(sb, 'parent', None) is not self:
                sb.set_parent(self)
        self._place_buttons()

    def set_position(self, pos, screen=None):
        super().set_position(pos, screen)
        if self._is_ready:
            self._place_buttons()

    def find_button(self, text):
        for button in self.select_buttons:
            if button.text == text:
                return button
        return None

    def get_selected_texts(self) -> list:
        l = []
        for button in self.select_buttons:
            if button.get_selected():
                l.append(button.text)
        return l

    def add_select_button(self, sb: selectButton):
        self.select_buttons.append(sb)
        self._relayout()

    def check_selected(self):
        self.select_number = 0
        for button in self.select_buttons:
            if button.get_selected():
                self.select_number += 1
        if self.select_number >= self.max_selected:
            for button in self.select_buttons:
                if not button.get_selected():
                    button.disable()
        else:
            for button in self.select_buttons:
                button.enable()

    def update(self, screen, mouse_, *args, **kwargs):
        if self._hide:
            return
        self.image.fill((0, 0, 0, 0))
        for i in self.select_buttons:
            i.update(self.image, mouse_)
        if event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down():
            self.check_selected()
        self.draw(screen)


if __name__ == '__main__':
    import sys
    from mypgui import mouse


    def test_select_rect():
        pygame.init()
        screen = pygame.display.set_mode((640, 480))
        screen.fill(colors.white)
        pygame.display.set_caption('test select rect')
        select_rect = selectGroup(('mid', 100), width=24, texts=['你是人类吗？', '我是傻逼!', '答辩'],
                                  select_image_size=24, max_selected=2)
        clock = pygame.time.Clock()
        mouse_ = mouse.Mouse()
        running = True

        while running:
            event.update_event()
            if pygame.QUIT in event.current_event:
                pygame.quit()
                sys.exit()
            mouse_.update(screen)
            select_rect.update(screen, mouse_)
            clock.tick(60)
            pygame.display.flip()


    test_select_rect()
