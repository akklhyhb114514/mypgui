"""Editable multi-line text widget for mypgui."""

import os
from time import monotonic

import pygame

from mypgui import colors, event, font, mouse, scroll_button, string_image, string_solver, ui_base


class Text(ui_base.uiBase):
    """A fixed-size text editor with selection and optional scroll bars."""
    os.environ['SDL_IME_SHOW_UI'] = '1'

    def __init__(self, pos, size, bg_color=colors.windows_bg_light, fg_color=None,
                 font_config='', layer=0, tag='', parent=None, doDisplayUpdate=True,
                 cursor_width=2, cursor_color=colors.windows_bg_wl, sb_width=10,
                 select_color=colors.sky_blue, changeable=True, show_scroll=(True, True)):
        """创建固定尺寸的可编辑多行文本组件。

        参数:
            pos: 组件位置 ``(x, y)``。支持 ``uiBase`` 的布局表达式，
                例如 ``'mid'``、``'right'`` 和 ``'bottom'``。
            size: 组件尺寸 ``(width, height)``。支持 ``'width'``、
                ``'height-24'`` 等布局表达式。
            bg_color: 背景颜色、``pygame.Surface`` 或图片路径。图片会缩放到
                文本视口大小；颜色可以是 RGB/RGBA 元组。
            fg_color: 普通文字颜色。为 ``None`` 时使用 ``font.default_fg_color``。
            font_config: 字体配置前缀。为空时使用普通文字渲染，否则原样添加到
                每一行文字前，适用于项目的颜色/字体字符串格式。
            layer: 绘制层级，数值越大越靠前。
            tag: 组件标识。为空时由 ``uiBase`` 自动生成。
            parent: 父组件或目标 ``pygame.Surface``。为 ``None`` 时使用当前窗口。
            doDisplayUpdate: ``draw`` 后是否立即刷新显示区域。
            cursor_width: 光标宽度，单位为像素。
            cursor_color: 光标颜色，可以是 RGB/RGBA 元组。
            sb_width: 滚动条宽度，单位为像素。
            select_color: 选中文本的背景颜色，可以是 RGB/RGBA 元组。
            changeable: 是否允许键盘和输入法修改文本。为 ``False`` 时仍可选择
                和滚动文本。
            show_scroll: 是否显示滚动条，格式为 ``(vertical, horizontal)``。
        """
        self.bg_color = bg_color
        self.fg_color = font.default_fg_color if fg_color is None else fg_color
        self.font_config = font_config
        self.cursor_width = max(1, int(cursor_width))
        self.cursor_color = cursor_color
        self.select_color = select_color
        
        self.changeable = changeable
        self.sb_width = max(0, int(sb_width))
        self.show_scroll = show_scroll
        
        self._text = ''
        self.lines = ['']
        self.cursor = 0
        self.anchor = None
        self.scroll_x = 0
        self.scroll_y = 0
        self._preferred_x = None
        
        self._focused = False
        self._dragging = False
        self._cursor_visible = True
        
        self._blink_at = monotonic()
        
        self._last_mouse = mouse.Mouse()
        
        self._background_source = None
        self._background_image = None
        self._on_typing_func = None
        
        self._line_images = []
        self._line_widths = []
        self._line_heights = []
        self._line_positions = []
        self._line_char_positions = []
        
        self._content_width = 0
        self._content_height = 0
        self._viewport_width = 1
        self._viewport_height = 1
        
        self.sb_x = None
        self.sb_y = None
        
        self.rect = pygame.Rect(0, 0, 0, 0)
        super().__init__(pos, size, layer, tag, parent, doDisplayUpdate)
        if isinstance(bg_color, pygame.Surface):
            self._background_source = bg_color.copy()
        elif isinstance(bg_color, (str, os.PathLike)):
            self._background_source = pygame.image.load(os.fspath(bg_color)).convert_alpha()
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.rect.size = self.size
        
        self._resize_viewport()
        self._create_scrollbars()
        self._rebuild()
        mouse.init_cursor()

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        self.set_text(value)

    def _resize_viewport(self):
        self._viewport_width = max(1, self.size[0] - (self.sb_width if self.show_scroll[0] else 0))
        self._viewport_height = max(1, self.size[1] - (self.sb_width if self.show_scroll[1] else 0))
        if self._background_source is not None:
            self._background_image = pygame.transform.scale(
                self._background_source, (self._viewport_width, self._viewport_height))

    def _create_scrollbars(self):
        if self.show_scroll[0]:
            self.sb_y = scroll_button.ScrollButton(
                (self._viewport_width, 0), (self.sb_width, self._viewport_height),
                self._viewport_height, 1, None, colors.gray, colors.white, tag='sb_y')
            self.sb_y.set_parent(self)
        if self.show_scroll[1]:
            self.sb_x = scroll_button.ScrollButton(
                (0, self._viewport_height), (self._viewport_width, self.sb_width),
                self._viewport_width, 0, None, colors.gray, colors.white,
                tag='sb_x', trace_mouse_wheel=False)
            self.sb_x.set_parent(self)

    def _destroy_scrollbars(self):
        for scrollbar in (self.sb_x, self.sb_y):
            if scrollbar is not None:
                scrollbar.destroy()
        self.sb_x = self.sb_y = None

    def _line_source(self, value):
        return (f'{self.font_config}{value}' if self.font_config else
                string_solver.create_color_string(value, self.fg_color))

    def _render(self, value):
        source = self._line_source(value)
        image = string_image.create_line(source, (0, 0, 0, 0))[0]
        if not value:
            height = string_image.get_font(f'{font.default_font_size}_0').get_linesize()
            image = pygame.Surface((0, height), pygame.SRCALPHA)
        return image

    def _rebuild(self):
        self._line_images = [self._render(line) for line in self.lines]
        self._line_widths = [image.get_width() for image in self._line_images]
        self._line_char_positions = [None] * len(self.lines)
        base_height = string_image.get_font(f'{font.default_font_size}_0').get_linesize()
        self._line_heights = [max(base_height, image.get_height()) for image in self._line_images]
        self._line_positions = []
        position = 0
        for height in self._line_heights:
            self._line_positions.append(position)
            position += height
        self._content_height = position
        self._content_width = max(self._line_widths, default=0)
        self._sync_scrollbars()
        self._ensure_cursor_visible()
        self._redraw()

    def _sync_scrollbars(self):
        if self.sb_y is not None:
            self.sb_y.set_length(max(self._content_height, self._viewport_height))
            self.scroll_y = min(self.scroll_y, max(0, self.sb_y.total_length - self.sb_y.size[1]))
            self.sb_y.now_pos = self.scroll_y
            self.sb_y.update_button_positon()
        if self.sb_x is not None:
            total = max(self._content_width + self.cursor_width + 1, self._viewport_width)
            self.sb_x.set_length(total)
            self.scroll_x = min(self.scroll_x, max(0, self.sb_x.total_length - self.sb_x.size[0]))
            self.sb_x.now_pos = self.scroll_x
            self.sb_x.update_button_positon()

    def update_size(self, screen=None):
        old_size = self.size
        super().update_size(screen)
        if self.size == old_size:
            return
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.rect.size = self.size
        self._resize_viewport()
        if self.sb_y is not None:
            self.sb_y.set_size((self.sb_width, self._viewport_height))
            self.sb_y.set_position((self._viewport_width, 0))
        if self.sb_x is not None:
            self.sb_x.set_size((self._viewport_width, self.sb_width))
            self.sb_x.set_position((0, self._viewport_height))
        self._sync_scrollbars()
        self._ensure_cursor_visible()
        self._redraw()

    def set_show_scroll(self, show_scroll):
        value = tuple(show_scroll)
        if value == self.show_scroll:
            return
        self._destroy_scrollbars()
        self.show_scroll = value
        self._resize_viewport()
        self._create_scrollbars()
        self._sync_scrollbars()
        self._redraw()

    def _line_col(self):
        remaining = self.cursor
        for number, line in enumerate(self.lines):
            if remaining <= len(line):
                return number, remaining
            remaining -= len(line) + 1
        return len(self.lines) - 1, len(self.lines[-1])

    def _index(self, line, column):
        return sum(len(value) + 1 for value in self.lines[:line]) + column

    def _char_x(self, line, column):
        positions = self._line_char_positions[line]
        if positions is None:
            value = self.lines[line]
            positions = string_image.get_char_positions(self._line_source(value))
            if len(positions) < len(value) + 1:
                positions = list(positions) + [positions[-1]] * (len(value) + 1 - len(positions))
            self._line_char_positions[line] = positions
        return positions[max(0, min(column, len(positions) - 1))]

    def _line_from_y(self, y):
        target = y + self.scroll_y
        for number, start in enumerate(self._line_positions):
            if target < start + self._line_heights[number]:
                return number
        return len(self.lines) - 1

    def _index_from_pos(self, pos):
        line = self._line_from_y(pos[1])
        value = self.lines[line]
        x = max(0, pos[0] + self.scroll_x)
        for column in range(len(value) + 1):
            current = self._char_x(line, column)
            if current >= x:
                previous = self._char_x(line, column - 1) if column else 0
                chosen = column - 1 if column and x - previous < current - x else column
                return self._index(line, chosen)
        return self._index(line, len(value))

    def _selection(self):
        if self.anchor is None or self.anchor == self.cursor:
            return None
        return sorted((self.anchor, self.cursor))

    def _ensure_cursor_visible(self):
        if not self._line_positions:
            return
        line, column = self._line_col()
        top = self._line_positions[line]
        bottom = top + self._line_heights[line]
        if top < self.scroll_y:
            self.scroll_y = top
        elif bottom > self.scroll_y + self._viewport_height:
            self.scroll_y = bottom - self._viewport_height
        x = self._char_x(line, column)
        if x < self.scroll_x:
            self.scroll_x = x
        elif x + self.cursor_width >= self.scroll_x + self._viewport_width:
            self.scroll_x = x + self.cursor_width - self._viewport_width + 1
        self.scroll_x = max(0, min(self.scroll_x, max(0, self._content_width + self.cursor_width + 1 - self._viewport_width)))
        self.scroll_y = max(0, min(self.scroll_y, max(0, self._content_height - self._viewport_height)))
        self._sync_scrollbar_positions()

    def _sync_scrollbar_positions(self):
        for scrollbar, value in ((self.sb_x, self.scroll_x), (self.sb_y, self.scroll_y)):
            if scrollbar is not None:
                scrollbar.now_pos = value
                scrollbar.update_button_positon()

    def _redraw(self):
        if self._background_image is not None:
            self.image.blit(self._background_image, (0, 0))
        else:
            self.image.fill(self.bg_color)
        old_clip = self.image.get_clip()
        self.image.set_clip((0, 0, self._viewport_width, self._viewport_height))
        selection = self._selection()
        for line, line_image in enumerate(self._line_images):
            y = self._line_positions[line] - self.scroll_y
            if y + self._line_heights[line] < 0 or y > self._viewport_height:
                continue
            start = self._index(line, 0)
            end = start + len(self.lines[line])
            if selection and selection[0] <= end and selection[1] >= start:
                left = 0 if selection[0] <= start else self._char_x(line, selection[0] - start)
                right = self._line_widths[line] if selection[1] >= end else self._char_x(line, selection[1] - start)
                alpha = self.select_color[3] if len(self.select_color) > 3 else 120
                color = tuple(self.select_color[:3]) + (alpha,)
                pygame.draw.rect(self.image, color, (-self.scroll_x + left, y,
                                                     max(1, right - left), self._line_heights[line]))
            self.image.blit(line_image, (-self.scroll_x, y))
        if self._focused and self._cursor_visible:
            line, column = self._line_col()
            x = self._char_x(line, column) - self.scroll_x
            y = self._line_positions[line] - self.scroll_y
            pygame.draw.line(self.image, self.cursor_color, (x, y + 2),
                             (x, y + self._line_heights[line] - 2), self.cursor_width)
        self.image.set_clip(old_clip)
        self._draw_scrollbars()

    def _draw_scrollbars(self):
        for scrollbar in (self.sb_y, self.sb_x):
            if scrollbar is not None:
                scrollbar._draw(self.image, self._last_mouse)

    def _move_cursor(self, index, selecting=False):
        self.cursor = max(0, min(len(self._text), int(index)))
        if not selecting:
            self.anchor = None
        self._preferred_x = None
        self._ensure_cursor_visible()
        self._cursor_visible = True
        self._blink_at = monotonic()
        self._redraw()

    def set_text(self, value):
        if not isinstance(value, str):
            raise TypeError('text must be a str')
        self._text = value
        self.lines = value.split('\n')
        self.cursor = min(self.cursor, len(value))
        self.anchor = None
        self._preferred_x = None
        self._cursor_visible = True
        self._blink_at = monotonic()
        self._rebuild()

    def get_text(self):
        return self._text

    def _replace_selection(self, value):
        selected = self._selection()
        start, end = selected if selected else (self.cursor, self.cursor)
        self.set_text(self._text[:start] + value + self._text[end:])
        self._move_cursor(start + len(value))

    def insert(self, value, index=None):
        if not self.changeable:
            return
        if not isinstance(value, str):
            raise TypeError('text must be a str')
        if index is not None:
            self._move_cursor(index)
        self._replace_selection(value)

    def delete(self, start=None, end=None):
        if not self.changeable:
            return
        selected = self._selection()
        if start is None:
            start, end = selected if selected else (self.cursor, self.cursor + 1)
        if end is None:
            end = start + 1
        start, end = sorted((max(0, start), max(0, end)))
        self.set_text(self._text[:start] + self._text[end:])
        self._move_cursor(start)

    def when_typing(self):
        def decorator(function):
            self._on_typing_func = function
            return function
        return decorator

    def _move_vertical(self, delta, selecting=False):
        line, column = self._line_col()
        preferred = self._preferred_x if self._preferred_x is not None else self._char_x(line, column)
        target = max(0, min(len(self.lines) - 1, line + delta))
        target_column = len(self.lines[target])
        for candidate in range(len(self.lines[target]) + 1):
            if self._char_x(target, candidate) >= preferred:
                target_column = candidate
                break
        self._move_cursor(self._index(target, target_column), selecting)
        self._preferred_x = preferred

    def _key(self, key, modifiers):
        selecting = bool(modifiers & pygame.KMOD_SHIFT)
        line, _ = self._line_col()
        if selecting and self.anchor is None:
            self.anchor = self.cursor
        if key == pygame.K_c and modifiers & pygame.KMOD_CTRL:
            selected = self._selection()
            if selected:
                start, end = selected
                try:
                    if not pygame.scrap.get_init():
                        pygame.scrap.init()
                    pygame.scrap.put(pygame.SCRAP_TEXT, self._text[start:end].encode('utf-8') + b'\0')
                except (AttributeError, pygame.error):
                    pass
        elif key == pygame.K_v and modifiers & pygame.KMOD_CTRL and self.changeable:
            try:
                if not pygame.scrap.get_init():
                    pygame.scrap.init()
                clipboard = pygame.scrap.get(pygame.SCRAP_TEXT)
            except (AttributeError, pygame.error):
                clipboard = None
            if clipboard is not None:
                if isinstance(clipboard, bytes):
                    clipboard = clipboard.split(b'\0', 1)[0].decode('utf-8', errors='replace')
                self._replace_selection(clipboard)
                if self._on_typing_func:
                    self._on_typing_func()
        elif key == pygame.K_a and modifiers & pygame.KMOD_CTRL:
            self.anchor = 0
            self._move_cursor(len(self._text), True)
        elif key == pygame.K_RETURN and self.changeable:
            self._replace_selection('\n')
        elif key == pygame.K_LEFT:
            self._move_cursor(self.cursor - 1, selecting)
        elif key == pygame.K_RIGHT:
            self._move_cursor(self.cursor + 1, selecting)
        elif key == pygame.K_UP:
            self._move_vertical(-1, selecting)
        elif key == pygame.K_DOWN:
            self._move_vertical(1, selecting)
        elif key == pygame.K_HOME:
            self._move_cursor(self._index(line, 0), selecting)
        elif key == pygame.K_END:
            self._move_cursor(self._index(line, len(self.lines[line])), selecting)
        elif key == pygame.K_BACKSPACE and self.changeable:
            if self._selection():
                self._replace_selection('')
            elif self.cursor:
                self.delete(self.cursor - 1, self.cursor)
        elif key == pygame.K_DELETE and self.changeable:
            if self._selection():
                self._replace_selection('')
            elif self.cursor < len(self._text):
                self.delete(self.cursor, self.cursor + 1)

    def _update_scrollbars(self, mouse_):
        changed = False
        for scrollbar, axis in ((self.sb_y, 'y'), (self.sb_x, 'x')):
            if scrollbar is None:
                continue
            old_pos = scrollbar.get_pos()
            scrollbar.update(self.image, mouse_)
            new_pos = scrollbar.get_pos()
            if new_pos != old_pos:
                if axis == 'x':
                    self.scroll_x = int(new_pos)
                else:
                    self.scroll_y = int(new_pos)
                changed = True
        if changed:
            self._redraw()

    def _update_ime_rect(self, absolute=None):
        if not self.changeable:
            return
        if absolute is None:
            absolute = self.get_absolute_rect()
        line, column = self._line_col()
        x = absolute.x + self._char_x(line, column) - self.scroll_x
        y = absolute.y + self._line_positions[line] - self.scroll_y
        pygame.key.set_text_input_rect((x, y, self.cursor_width, self._line_heights[line]))

    def update(self, screen, mouse_, *args, **kwargs):
        if self._hide:
            return
        self._last_mouse.x = mouse_.rect.x
        self._last_mouse.y = mouse_.rect.y
        absolute = self.get_absolute_rect()
        inside = bool(mouse_ and absolute.collidepoint(mouse_.rect.topleft))
        local = (mouse_.rect.x - absolute.x, mouse_.rect.y - absolute.y) if mouse_ else (0, 0)
        on_scrollbar = inside and ((self.sb_y is not None and local[0] >= self._viewport_width and local[1] < self._viewport_height) or
                                   (self.sb_x is not None and local[1] >= self._viewport_height and local[0] < self._viewport_width))
        left_click = event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down()
        if event.has_event(pygame.MOUSEMOTION):
            if inside and not on_scrollbar:
                mouse_.set_cursor('textmarker')
            elif mouse_:
                mouse_.set_cursor('thickarrow')
            if self._dragging:
                self._move_cursor(self._index_from_pos(local), True)
        if left_click and inside and not on_scrollbar:
            self._focused = True
            self._dragging = True
            self.anchor = self._index_from_pos(local)
            self._move_cursor(self.anchor, True)
            if self.changeable:
                pygame.key.start_text_input()
                self._update_ime_rect(absolute)
            event.set_mouse_target(self, self.layer)
        elif left_click and not inside:
            if self._focused and self.changeable:
                pygame.key.stop_text_input()
            self._focused = False
            self._dragging = False
            self._cursor_visible = True
            self._redraw()
        if event.has_event(pygame.MOUSEBUTTONUP):
            self._dragging = False
        if event.has_event(pygame.KEYDOWN) and self._focused:
            value = event.event_datas[pygame.KEYDOWN]
            self._key(value.key, value.mod)
            if self.changeable:
                pygame.key.start_text_input()
                self._update_ime_rect(absolute)
        if event.has_event(pygame.TEXTINPUT) and self._focused and self.changeable:
            self._replace_selection(event.event_datas[pygame.TEXTINPUT].text)
            self._update_ime_rect(absolute)
            if self._on_typing_func:
                self._on_typing_func()
        if self._focused and monotonic() - self._blink_at >= 0.5:
            self._cursor_visible = not self._cursor_visible
            self._blink_at = monotonic()
            self._redraw()
        self._update_scrollbars(mouse_)
        self.draw(screen)

    def destroy(self):
        self._destroy_scrollbars()
        return super().destroy()


class TextGroup:
    """Small compatibility collection for ``Text`` instances."""

    def __init__(self):
        self.texts = {}
        self._fallback_mouse = mouse.Mouse()

    def add(self, text):
        self.texts[text.tag] = text

    def remove(self, text):
        key = text.tag if hasattr(text, 'tag') else text
        return self.texts.pop(key, None)

    def find(self, text):
        key = text.tag if hasattr(text, 'tag') else text
        return self.texts.get(key)

    def update(self, screen, mouse_=None, *args, **kwargs):
        if mouse_ is None:
            mouse_ = self._fallback_mouse
        for text in list(self.texts.values()):
            if not text._destroyed:
                text.update(screen, mouse_)

    def draw_texts(self, screen):
        for text in self.texts.values():
            text.draw(screen)

    def del_all(self):
        for text in list(self.texts.values()):
            text.destroy()
        self.texts.clear()


def test_text():
    """Run a small interactive demo of the Text widget."""
    from mypgui import menu

    pygame.init()
    screen = pygame.display.set_mode((800, 600), pygame.RESIZABLE)
    pygame.display.set_caption('test for text')
    menu_button = menu.MenuButton(
        (0, 0), (100, 24), text='选项',
        menu_texts=['新建', '保存', ' $^ ', '设置'],
        menu_line_height=28,
        tag='menu_button',
        doDisplayUpdate=False,
    )
    text = Text((0, 24), ('width', 'height-24'), doDisplayUpdate=False)
    pointer = mouse.Mouse()
    clock = pygame.time.Clock()

    while True:
        event.update_event()
        event.handle_exit()
        pointer.update()
        text.update(screen, pointer)
        menu_button.update(screen, pointer)
        pygame.display.flip()
        clock.tick(60)


if __name__ == '__main__':
    test_text()
