import pygame

import mypgui
from mypgui import colors
from mypgui import frame
from mypgui import paragraph
from mypgui import scroll_button
from mypgui import string_image


class Menu(frame.Frame):
    SEPARATOR = ' $^ '

    def __init__(self, pos, size, bg_color=colors.white, layer=0, line_height=32, sb_width=8,
                 curse_color=(211, 211, 211, 64), tag='', doDisplayUpdate=True, separator_height=8):
        """
        :param pos: 菜单位置
        :param size: 菜单尺寸
        :param bg_color: 菜单背景颜色
        :param layer: 菜单绘制顺序
        :param line_height: 选中区域的默认高度；普通菜单项按字体实际高度布局
        :param separator_height: 分隔符占用的高度
        :param sb_width: 滚动条宽度
        :param curse_color: 当前选中项的背景颜色
        :param tag: 菜单的字符串标识
        set_element中[' $^ ']表示分隔符
        """
        
        frame.Frame.__init__(self, pos, size, bg_color, layer, tag=tag, doDisplayUpdate=doDisplayUpdate)
        self.paragraph = paragraph.Paragraph(None, '', ('left', 'top'), bg_color=colors.white, align='left')
        self.add(self.paragraph)
        if size is None:
            self.str_size = (0, 0)
            self._ready()
            self.size = None
        self.curse_color = curse_color
        if self.size:
            self.sb_y = scroll_button.ScrollButton(('right', 'top'), (sb_width, self.size[1]), 0, 1, None, colors.gray,
                                                   colors.white,
                                                   tag='sb_y')
            self.sb_x = scroll_button.ScrollButton(('left', 'bottom'), (self.size[0], sb_width), 0, 0, None,
                                                   colors.gray,
                                                   colors.white,
                                                   tag='sb_x')
            self.add(self.sb_y, self.sb_x)

            @self.sb_y.when_wheeling()
            def method_y():
                self.image_h = self.sb_y.get_pos()

            @self.sb_x.when_wheeling()
            def method_x():
                self.image_w = self.sb_x.get_pos()
        else:
            self.sb_y = None
            self.sb_x = None
        self.image_h = 0
        self.image_w = 0
        self.elements = {}  # 键: 显示内容, 值: 返回值
        self.text = ''
        self.line_height = line_height
        self.separator_height = max(1, separator_height)
        self._row_positions = []
        self._row_heights = []
        self._row_images = []
        self._row_items = []
        self.curse = -1
        self.basic_image = None
        self.sb_width = sb_width
        self._on_clicked_func = None
        self._dict_backup = {}
        if self.size:
            self.curse_image = pygame.surface.Surface((self.size[0], self.line_height)).convert_alpha()
            self.curse_image.fill(self.curse_color)
        self.mode = 'dict'
        self.update_text()

    def set_read_mode(self, mode):
        '''
        设置element的返回方式
        :param mode: 'dict' / 'list'
        :return:
        '''
        if mode not in ('dict', 'list'):
            raise ValueError('mode只能为dict或list')
        if mode == self.mode:
            return
        if mode == 'list':
            self._dict_backup = dict(self.elements)
            self.elements = list(self.elements)
        else:
            self.elements = {item: self._dict_backup.get(item) for item in self.elements}
            self._dict_backup = {}
        self.mode = mode
        self.curse = -1
        self.update_text()

    def _is_separator(self, item):
        return self.mode == 'list' and str(item) == self.SEPARATOR

    def _iter_items(self):
        return list(self.elements) if self.mode == 'list' else list(self.elements.keys())

    def _rebuild_rows(self):
        """Build the measured row layout used by rendering and hit testing."""
        self._row_positions = []
        self._row_heights = []
        self._row_images = []
        self._row_items = self._iter_items()
        content_width = 0
        content_height = 0
        for item in self._row_items:
            self._row_positions.append(content_height)
            if self._is_separator(item):
                row_image = None
                row_height = self.separator_height
            else:
                row_image = string_image.create_line(str(item), (0, 0, 0, 0))[0]
                # Use the font's measured height so menu content stays compact.
                row_height = row_image.get_height()
                content_width = max(content_width, row_image.get_width())
            self._row_images.append(row_image)
            self._row_heights.append(row_height)
            content_height += row_height

        content_image = pygame.Surface((max(1, content_width), max(1, content_height)), pygame.SRCALPHA)
        content_image.fill((0, 0, 0, 0))
        for row_index, row_image in enumerate(self._row_images):
            if row_image is not None:
                y = self._row_positions[row_index] + (self._row_heights[row_index] - row_image.get_height()) // 2
                content_image.blit(row_image, (0, y))
        self.paragraph.image = content_image
        self.paragraph.rect.size = content_image.get_size()
        self.paragraph.size = content_image.get_size()

    def _get_display_text(self):
        if self.mode != 'list':
            return '\n'.join(str(i) for i in self.elements)
        return '\n'.join(' ' if self._is_separator(i) else str(i) for i in self.elements)

    def _display_row_to_index(self, row):
        if row < 0 or row >= len(self._row_items):
            return None
        if self._is_separator(self._row_items[row]):
            return None
        return row

    def _draw_separator_lines(self):
        if self.mode != 'list' or not self.size:
            return
        for row_index, item in enumerate(self._row_items):
            if self._is_separator(item):
                y = self._row_positions[row_index] + self._row_heights[row_index] // 2 - self.image_h
                pygame.draw.line(self.image, colors.gray,
                                 (8 - self.image_w, y), (self.size[0] - 8 - self.image_w, y), 2)

    def _draw_separator_lines_on_screen(self, screen):
        if self.mode != 'list' or self.size:
            return
        width = self.paragraph.image.get_width()
        for row_index, item in enumerate(self._row_items):
            if self._is_separator(item):
                y = (self._row_positions[row_index] + self._row_heights[row_index] // 2
                     - self.image_h + self.rect.y)
                pygame.draw.line(screen, colors.gray,
                                 (self.rect.x + 8, y), (self.rect.x + max(8, width - 8), y), 2)

    def _draw_curse(self, target, offset=(0, 0), width=None):
        if self.curse < 0 or self.curse >= len(self._row_heights):
            return
        x_offset, y_offset = offset
        row_y = self._row_positions[self.curse] - self.image_h + y_offset
        row_height = self._row_heights[self.curse]
        if width is None:
            width = self.paragraph.image.get_width()
        color = (*self.curse_color[:3], 120) if len(self.curse_color) == 3 else self.curse_color
        overlay = getattr(self, 'curse_image', None)
        if overlay is None or overlay.get_size() != (max(1, width), max(1, row_height)):
            overlay = pygame.Surface((max(1, width), max(1, row_height)), pygame.SRCALPHA)
            self.curse_image = overlay
        overlay.fill(color)
        target.blit(overlay, (x_offset, row_y))

    def _draw_background_on_screen(self, screen):
        if self.size:
            return
        pygame.draw.rect(screen, self.bg_color,
                         (self.rect.x, self.rect.y,
                          self.paragraph.image.get_width(), self.paragraph.image.get_height()))

    def update_surface(self):
        self._rebuild_rows()
        self.update_sb()
        self._sync_scroll_position()

    def update_text(self):
        self.text = self._get_display_text()
        self.update_surface()
        self.update_curse_image()

    def update_curse_image(self):
        self.curse_image = None

    def update_sb(self):
        if self.size:
            self.sb_y.set_length(self.paragraph.image.get_height() + self.sb_width)
            self.sb_x.set_length(self.paragraph.image.get_width() + self.sb_width)

    def _sync_scroll_position(self):
        self.image_h = int(self.sb_y.get_pos()) if self.sb_y else 0
        self.image_w = int(self.sb_x.get_pos()) if self.sb_x else 0

    def add_element(self, key, value=None):
        if self.mode == 'dict':
            self.elements[key] = value
        elif self.mode == 'list':
            self.elements.append(key)
        self.update_text()

    def del_element(self, key):
        if self.mode == 'dict':
            del self.elements[key]
        else:
            self.elements.remove(key)
        self.update_text()

    def set_element(self, elements):
        """Replace menu data and infer list/dict mode from the input type."""
        if isinstance(elements, (str, bytes)):
            raise TypeError('elements must be a dict or a sequence of menu items')
        if isinstance(elements, dict):
            if self.mode != 'dict':
                self.mode = 'dict'
                self.curse = -1
            self.elements = dict(elements)
        else:
            if self.mode != 'list':
                self.mode = 'list'
                self.curse = -1
            self.elements = list(elements)
            self._dict_backup = {}
        self.update_text()

    def set_size(self, size, screen=None):
        if not self.size:
            raise ValueError('未初始化size的menu不支持修改size')
        self.str_size = size
        self.update_size(screen)
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.image_copy = pygame.Surface(self.size, pygame.SRCALPHA)
        self.image_copy.fill(self.bg_color)
        self.rect.size = self.size
        self.update_position(screen)
        if self.sb_y:
            self.sb_y.set_size((self.sb_width, self.size[1]))
            self.sb_y.update_position(self.image)
        if self.sb_x:
            self.sb_x.set_size((self.size[0], self.sb_width))
            self.sb_x.update_position(self.image)
        self.update_sb()
        self._sync_scroll_position()
        self.update_curse_image()
        self.refresh_children_rects()

    def draw_curse(self):
        self._draw_curse(self.image, offset=(-self.image_w, 0), width=self.size[0])

    def handle_click(self):
        if self._on_clicked_func:
            if self.mode == 'list':
                index = self._display_row_to_index(self.curse)
                if index is None:
                    return
                self._on_clicked_func(index)
            else:
                keys = self._iter_items()
                if 0 <= self.curse < len(keys):
                    self._on_clicked_func(self.elements.get(keys[self.curse]))

    def hide_sb(self, x: bool = False, y: bool = False):
        if self.size:
            if y:
                self.sb_y.hide()
            else:
                self.sb_y.show()
            if x:
                self.sb_x.hide()
            else:
                self.sb_x.show()

    def command(self):
        def decorator(func):
            self._on_clicked_func = func
            return func

        return decorator

    def is_mouse_in(self, mouse) -> bool:
        if self.size:
            return super().is_mouse_in(mouse)
        if not mouse:
            return False
        absolute = self.get_absolute_rect()
        return pygame.Rect(absolute.topleft, self.paragraph.image.get_size()).collidepoint(mouse.rect.topleft)

    def is_mouse_in_paragraph(self) -> bool:
        x, y = self.mouse.rect.x, self.mouse.rect.y
        if self.size:
            width, height = self.size[0], self.size[1]
            if self.sb_y is not None and not self.sb_y._hide:
                width -= self.sb_width
            if self.sb_x is not None and not self.sb_x._hide:
                height -= self.sb_width
        else:
            width = self.paragraph.image.get_width()
            height = self.paragraph.image.get_height()
        return 0 <= x < width and 0 <= y < height

    def set_position(self, pos, screen=None):
        self.pos = pos
        if screen is not None:
            self.update_position(screen)
        elif isinstance(pos[0], str) or isinstance(pos[1], str):
            self.update_position()
        else:
            self.rect.x, self.rect.y = pos
            self._update_real_rect()
        # self.paragraph.set_position(pos, screen)

    def _row_at_y(self, y):
        content_y = y + self.image_h
        for row_index, row_start in enumerate(self._row_positions):
            if content_y < row_start + self._row_heights[row_index]:
                return row_index
        return -1

    def update(self, screen, mouse, *args, **kwargs):
        if not self._hide:
            # print(self.elements, self.rect.x, self.rect.y)
            self.transform_mouse_position(mouse)
            if mypgui.event.has_event(pygame.MOUSEMOTION) or (
                    mypgui.event.has_event(pygame.MOUSEBUTTONDOWN) and mypgui.event.is_mouse_button_down()):
                if self.is_mouse_in_paragraph():
                    self.curse = self._row_at_y(self.mouse.rect.y)
                    if self._display_row_to_index(self.curse) is None:
                        self.curse = -1
                else:
                    self.curse = -1
            if mypgui.event.has_event(pygame.MOUSEBUTTONDOWN) and mypgui.event.is_mouse_button_down():
                if self.is_mouse_in_paragraph() and self.curse >= 0:
                    mypgui.event.set_mouse_target(self, self.layer)
                    if mypgui.event.is_mouse_target(self):
                        self.handle_click()
                        if self._hide:
                            return
            if self.size:
                self.sb_y.update(self.image, mouse)
                self.sb_x.update(self.image, mouse)
                if (self.sb_y._hide and mypgui.event.has_event(pygame.MOUSEWHEEL)
                        and self.is_mouse_in_paragraph()):
                    self.sb_y.update_now_pos(
                        -mypgui.event.event_datas[pygame.MOUSEWHEEL].y * 20)
                self._sync_scroll_position()
                self.image.blit(self.image_copy, (0, 0))
                self.draw_curse()
                paragraph_image = self.paragraph.image
                source_x = max(0, self.image_w)
                source_y = max(0, self.image_h)
                source_w = min(max(0, self.size[0]),
                               max(0, paragraph_image.get_width() - source_x))
                source_h = min(max(0, self.size[1]),
                               max(0, paragraph_image.get_height() - source_y))
                if source_w > 0 and source_h > 0:
                    self.image.blit(paragraph_image, (0, 0),
                                    (source_x, source_y, source_w, source_h))
                self._draw_separator_lines()
                if not self.sb_y._hide:
                    self.sb_y.blit_to(self.image)
                if not self.sb_x._hide:
                    self.sb_x.blit_to(self.image)
                self.draw_image(screen)
            else:
                self._draw_background_on_screen(screen)
                self._draw_curse(screen, offset=(self.rect.x, self.rect.y), width=self.paragraph.image.get_width())
                self.draw(screen)
                self._draw_separator_lines_on_screen(screen)
                self.display_update(screen, pygame.Rect(self.rect.x, self.rect.y,
                                                         self.paragraph.image.get_width(),
                                                         self.paragraph.image.get_height()))


class MenuButton(mypgui.button.Button):
    def __init__(self, pos, size, text, image=None, menu_size=None, menu_texts=None,
                 menu_bg_color=colors.windows_button_bg, menu_line_height=32,
                 bg_color=colors.windows_button_bg, align='center',
                 depth=0.8, doDisplayUpdate=True, buttonVoice=None,
                 image_border=1, deep_color=(128, 128, 128), parent=None,
                 layer=0, tag=''):
        super().__init__(None, pos, size, bg_color, text, align, image, tag,
                         layer, depth, doDisplayUpdate, buttonVoice,
                         image_border, deep_color, parent)
        self.menu = None
        self.show_menu = False
        self.menu_texts = menu_texts
        self.menu_bg_color = menu_bg_color
        self.menu_method = None
        if menu_size is None:
            self.menu_size = None
        else:
            self.menu_size = (self.rect.width if menu_size[0] == 'width' else menu_size[0], menu_size[1])
        self.menu = Menu((self.rect.x, self.rect.bottom), self.menu_size, bg_color=menu_bg_color,
                         line_height=menu_line_height, tag='menu', doDisplayUpdate=doDisplayUpdate)
        self.menu.parent = self.parent
        self.menu.set_read_mode('list')
        self.menu.set_element(menu_texts if menu_texts else [])
        self.menu.hide_sb(y=True, x=True)
        self.menu.hide()
        self._on_click_func = self._toggle_menu

        @self.menu.command()
        def method1(index):
            if self.menu_method:
                self.menu_method(index)
            self.show_menu = False
            self.menu.hide()

    def _toggle_menu(self):
        self.show_menu = not self.show_menu
        if self.show_menu:
            self.menu.show()
        else:
            self.menu.hide()

    def reset_option(self, text_list: list):
        self.menu.set_element(text_list)

    def add_option(self, text: list | str):
        if isinstance(text, str):
            self.menu.add_element(text)
            return
        for i in text:
            self.menu.add_element(i)

    def del_option(self, text: list | str):
        if isinstance(text, str):
            self.menu.del_element(text)
            return
        for i in text:
            self.menu.del_element(i)

    def command(self):
        def decorator(func):
            self.menu_method = func
            return func

        return decorator

    def set_parent(self, parent):
        super().set_parent(parent)
        if self.menu is not None and not self.menu._destroyed:
            self.menu.parent = self.parent

    def _update_menu_position(self):
        local = (self.rect.x, self.rect.bottom)
        if self.menu.rect.topleft != local:
            self.menu.set_position(local)

    def hide(self):
        super().hide()
        self.show_menu = False
        if self.menu is not None:
            self.menu.hide()

    def destroy(self):
        if self.menu is not None and not self.menu._destroyed:
            self.menu.destroy()
        return super().destroy()

    def update(self, screen, mouse):
        mypgui.button.Button.update(self, screen, mouse)
        self._update_menu_position()
        if (mypgui.event.has_event(pygame.MOUSEBUTTONDOWN) and
                not self.is_mouse_in(mouse) and not self.menu.is_mouse_in(mouse)):
            self.show_menu = False
            self.menu.hide()
        self.menu.update(screen, mouse)


if __name__ == '__main__':
    def test_menu():
        pygame.init()
        mypgui.font.set_default_font('Microsoft YaHei')
        screen = pygame.display.set_mode((400, 500))
        pygame.display.set_caption('test for menu')
        mo = mypgui.mouse.Mouse()
        m = Menu(('left', 'top'), (300, 400))
        m.set_read_mode('list')
        m.set_element(['a', ' $^ ', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', ])
        running = 1
        while running:
            mypgui.event.update_event()
            for e in mypgui.event.get_event():
                if e == pygame.QUIT:
                    running = 0
            mo.update()
            m.update(screen, mo)
            pygame.display.flip()
        m.set_read_mode('dict')
        m.set_element({'a': 1, 'b': 0})
        running = 1
        while running:
            mypgui.event.update_event()
            for e in mypgui.event.get_event():
                if e == pygame.QUIT:
                    running = 0
            mo.update()
            m.update(screen, mo)
            pygame.display.flip()


    test_menu()
