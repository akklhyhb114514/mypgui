# 功能最全最好的entry输入框

import os
import warnings
from time import monotonic

import pygame

from mypgui import colors, ui_base, string_image, event, mouse, label


class Entry(ui_base.uiBase):
    os.environ["SDL_IME_SHOW_UI"] = "1"

    def __init__(self, pos, size, bg_color=colors.windows_button_bg, font_config=''
                 , layer=0, tag='', parent=None, doDisplayUpdate=True,
                 flash_speed=30, cursor_width=2, cursor_color=colors.windows_bg_wl, select_color=colors.sky_blue,
                 changeable=True, show_string=None, save_cursor=False):
        """
        :param pos: 输入框位置
        :param size: 输入框尺寸
        :param bg_color: 输入框背景颜色
        :param font_config: 文本字体配置前缀
        :param layer: 组件绘制顺序
        :param tag: 组件的字符串标识
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        :param flash_speed: 光标闪烁速度
        :param cursor_width: 光标宽度
        :param cursor_color: 光标颜色
        :param select_color: 选中文本背景颜色
        :param changeable: 是否允许编辑文本
        :param show_string: 非 None 时用于设置每个字符的显示宽度
        """
        
        ui_base.uiBase.__init__(self, pos, size, layer, tag, parent, doDisplayUpdate)
        mouse.init_cursor()
        self.bg_color = bg_color
        self.font_config = font_config
        self.w = 0
        self.cursor = None
        self._on_text_entry_func = None
        self.mouse_on = False
        self.mouse_in = False
        self.changeable = changeable
        self.flash_speed = flash_speed
        self.cursor_width = cursor_width
        self.cursor_color = cursor_color
        self.select_color = select_color
        self.last_time = monotonic()
        self.show_select_rect = False
        self.down_cursor = 0
        self.is_cursor_light = 0
        self.show_string = show_string
        self.set_text('')
        self.left_down = False
        self.right_down = False
        self.back_space_down = False
        self.save_cursor = save_cursor

    def set_text(self, text):
        self.text = text
        if self.cursor is not None:
            self.cursor = min(self.cursor, len(self.text))
        if self.show_string is not None:
            self.show_text = len(self.text) * self.show_string
        else:
            self.show_text = text
        self.fg_image = string_image.create_line(f'{self.font_config}{self.show_text}', split=self.cursor_width)[0]
        self.update_char_place()
        self.fg_rect = self.fg_image.get_rect()
        if hasattr(self, 'down_cursor'):
            self.down_cursor = max(0, min(self.down_cursor, len(self.char_place) - 1))
        if self.cursor is None:
            self.w = 0
        self.update_fg()
        if self.cursor is not None:
            self.update_w()
            self.show_cursor()

    def when_text_entry(self):
        
        def decorator(func):
            self._on_text_entry_func = func
            return func
        return decorator

    def update_char_place(self):
        positions = string_image.get_char_positions(f'{self.font_config}{self.show_text}')
        self.char_place = [self.cursor_width + value for value in positions]

    def reset_cursor(self):
        if self.cursor is None:
            warnings.warn('光标在重置时值已为None!', RuntimeWarning)
            return False
        self.cursor = None
        self.w = 0
        self.down_cursor = 0
        self.show_select_rect = False
        self.is_cursor_light = 0
        self.update_fg()
        return True

    def hide_cursor(self):
        self.is_cursor_light = 0
        self.update_fg()

    def show_cursor(self):
        if self.cursor is None or not (0 <= self.cursor < len(self.char_place)):
            return
        self.is_cursor_light = self.flash_speed
        if self.cursor > 0:
            pygame.draw.line(self.image, self.cursor_color,
                             (self.char_place[self.cursor] - self.w - self.cursor_width // 2, 2),
                             (self.char_place[self.cursor] - self.w - self.cursor_width // 2, self.size[1] - 4),
                             self.cursor_width)
        else:
            pygame.draw.line(self.image, self.cursor_color,
                             (self.cursor_width // 2, 2),
                             (self.cursor_width // 2, self.size[1] - 4),
                             self.cursor_width)

    def update_cursor(self):
        if self.cursor is not None:
            if self.is_cursor_light == self.flash_speed * 2:
                self.hide_cursor()
                self.is_cursor_light = 0
            elif self.is_cursor_light == self.flash_speed:
                self.show_cursor()
                self.is_cursor_light += 1
            else:
                self.is_cursor_light += 1

    def set_cursor_by_index(self, index):
        self.hide_cursor()
        if not self.char_place:
            self.cursor = 0
            self.show_cursor()
            return
        self.cursor = min(max(index, 0), len(self.char_place) - 1)
        self.update_w()
        self.show_cursor()

    def update_w(self):
        if self.cursor is None or not self.char_place or not (0 <= self.cursor < len(self.char_place)):
            return
        if self.char_place[self.cursor] >= self.size[0] + self.w:
            self.w = max(0, min(self.char_place[self.cursor] - self.size[0] + self.cursor_width,
                                self.fg_rect.width - self.size[0] + self.cursor_width))
            self.hide_cursor()
            self.show_cursor()
        elif self.char_place[self.cursor] <= self.w:
            self.w = max(0, self.char_place[self.cursor] - self.cursor_width)
            self.hide_cursor()
            self.show_cursor()

    def set_cursor_by_w(self, w):
        if self.cursor is not None:
            self.hide_cursor()
        self.cursor = self.get_cursor_by_w(w)
        self.update_w()
        self.show_cursor()

    def get_cursor_by_w(self, w):
        if not self.char_place:
            return 0
        w += self.w
        if w <= self.char_place[0]:
            return 0
        for i in range(1, len(self.char_place)):
            if self.char_place[i] >= w:
                previous = self.char_place[i - 1]
                if self.char_place[i] - w > w - previous:
                    return i - 1
                return i
        return len(self.char_place) - 1

    def hold_down(self):
        self.cursor = None
        self.w = 0
        self.down_cursor = 0
        self.show_select_rect = False
        self.is_cursor_light = 0
        self.update_fg()

    def draw_select_rect(self):
        if self.cursor is None or not self.char_place:
            return
        cursor = max(0, min(self.cursor, len(self.char_place) - 1))
        down_cursor = max(0, min(self.down_cursor, len(self.char_place) - 1))
        if cursor > down_cursor:
            pygame.draw.rect(self.image, self.select_color, (self.char_place[down_cursor] - self.w, 0,
                                                             self.char_place[cursor] - self.char_place[down_cursor],
                                                             self.size[1]))
        elif cursor < down_cursor:
            pygame.draw.rect(self.image, self.select_color, (self.char_place[cursor] - self.w, 0,
                                                             self.char_place[down_cursor] - self.char_place[cursor],
                                                             self.size[1]))

    def update_select_rect(self, w):
        w = self.get_cursor_by_w(w)
        if self.cursor != w:
            old_w = self.w
            self.cursor = w
            self.update_w()
            if old_w == self.w:
                self.update_fg()
                self.show_cursor()

    def update_fg(self):
        self.image.fill(self.bg_color)
        if self.show_select_rect:
            self.draw_select_rect()
        if self.fg_rect.width <= self.size[0]:
            self.image.blit(self.fg_image, (self.cursor_width, 0))
        else:
            self.image.blit(self.fg_image, (self.cursor_width, 0),
                            (self.w, 0, min(self.size[0] - self.cursor_width, self.fg_rect.width - self.w),
                             self.fg_rect.height))

    def insert(self, text : str):
        '''
        在光标位置插入文本
        :param text:
        :return:
        '''
        text = str(text)
        if self.cursor is None:
            self.set_cursor_by_index(0)
        self.set_text(self.text[0:self.cursor] + text + self.text[self.cursor:])
        self.set_cursor_by_index(self.cursor + len(text))

    def replace(self, text):
        '''
        把cursor与down_cursor直接的text替换为text
        :param text:
        :return:
        '''
        self.show_select_rect = False
        if self.cursor is None or self.down_cursor is None:
            return
        if self.down_cursor > self.cursor:
            self.set_text(self.text[0:self.cursor] + text + self.text[self.down_cursor:])
            self.set_cursor_by_index(self.cursor + len(text))
            #print(222)
        elif self.down_cursor < self.cursor:
            self.set_text(self.text[0:self.down_cursor] + text + self.text[self.cursor:])
            self.set_cursor_by_index(self.down_cursor + len(text))

    def delete(self):
        '''
        删除down_cursor和cursor之间的字符
        :return:
        '''
        if (self.text and self.cursor is not None and self.down_cursor is not None
                and self.cursor >= 0 and self.down_cursor >= 0):
            self.show_select_rect = False
            if self.down_cursor > self.cursor:
                self.set_text(self.text[0:self.cursor] + self.text[self.down_cursor:])
                self.set_cursor_by_index(self.cursor)
            elif self.down_cursor < self.cursor:
                self.set_text(self.text[0:self.down_cursor] + self.text[self.cursor:])
                self.set_cursor_by_index(self.down_cursor)
            self.down_cursor = self.cursor

    def backspace(self, n=1):
        '''
        删除光标前的字符
        :return:
        '''
        if self.cursor is None or self.cursor <= 0:
            return
        n = max(1, min(int(n), self.cursor))
        if self.text:
            self.set_text(self.text[0:self.cursor - n] + self.text[self.cursor:])
            self.set_cursor_by_index(self.cursor - n)

    def clear(self):
        self.text = ''
        self.show_text = ''
        self.fg_image = string_image.create_line(f'{self.font_config}', split=self.cursor_width)[0]
        self.update_char_place()
        self.fg_rect = self.fg_image.get_rect()
        self.cursor = None
        self.w = 0
        self.down_cursor = 0
        self.show_select_rect = False
        self.is_cursor_light = 0
        self.left_down = False
        self.right_down = False
        self.back_space_down = False
        self.update_fg()

    def _copy_selection(self):
        if (not self.show_select_rect or self.cursor is None
                or self.down_cursor is None or self.cursor == self.down_cursor):
            return
        start, end = sorted((self.cursor, self.down_cursor))
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            pygame.scrap.put(pygame.SCRAP_TEXT, self.text[start:end].encode('utf-8') + b'\0')
        except (AttributeError, pygame.error):
            pass

    def _paste(self):
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            clipboard = pygame.scrap.get(pygame.SCRAP_TEXT)
        except (AttributeError, pygame.error):
            return
        if clipboard is None:
            return
        if isinstance(clipboard, bytes):
            clipboard = clipboard.split(b'\0', 1)[0].decode('utf-8', errors='replace')
        if self.show_select_rect and self.cursor != self.down_cursor:
            self.replace(clipboard)
        else:
            self.insert(clipboard)
        if self._on_text_entry_func:
            self._on_text_entry_func()

    def set_size(self, size, screen=None):
        self.str_size = size
        self.update_size(screen)
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.rect.size = self.size
        if self.cursor is not None:
            self.update_w()
        self.update_fg()
        self.update_position(screen)

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.rect.size = self.size
        self.update_fg()
        if self.save_cursor and self.cursor is None:
            self.set_cursor_by_index(0)
        elif self.cursor is not None:
            self.update_w()
            self.show_cursor()
        self.update_position(screen)

    def get_text(self) -> str:
        '''
        正规获得text的方法
        :return:
        '''
        return self.text

    def update(self, screen, mouse_, *args, **kwargs):
        if not self._hide:
            left_click = event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down()
            if left_click:
                self.show_select_rect = False
                if not self.is_mouse_in(mouse_):
                    if self.cursor is not None and not self.save_cursor:
                        self.hold_down()
                else:
                    pygame.key.stop_text_input()
                    real_rect = self.get_absolute_rect()
                    self.set_cursor_by_w(mouse_.rect.x - real_rect.x)
                    if self.changeable:
                        pygame.key.start_text_input()
                        pygame.key.set_text_input_rect((real_rect.x, real_rect.bottom, 0, 0))
                    self.mouse_on = True
                    self.down_cursor = self.get_cursor_by_w(mouse_.rect.x - real_rect.x)
            if event.has_event(pygame.MOUSEBUTTONUP):
                self.mouse_on = False
            if event.has_event(pygame.MOUSEMOTION):
                if not self.mouse_in and self.is_mouse_in(mouse_):
                    mouse_.set_cursor('textmarker')
                    self.mouse_in = True
                elif self.mouse_in and not self.is_mouse_in(mouse_):
                    mouse_.set_cursor('thickarrow')
                    self.mouse_in = False
                if self.mouse_on:
                    self.show_select_rect = True
                    self.update_select_rect(mouse_.rect.x - self.get_absolute_rect().x)

            if event.has_event(pygame.KEYDOWN):
                if self.cursor is not None:
                    key_event = event.event_datas[pygame.KEYDOWN]
                    if key_event.mod & pygame.KMOD_CTRL and key_event.key == pygame.K_c:
                        self._copy_selection()
                    elif key_event.mod & pygame.KMOD_CTRL and key_event.key == pygame.K_v and self.changeable:
                        self._paste()
                    elif key_event.key == pygame.K_LEFT:
                        self.left_down = True
                        self.last_time = monotonic() - 0.1
                    elif key_event.key == pygame.K_RIGHT:
                        self.right_down = True
                        self.last_time = monotonic() - 0.1
                    elif key_event.key == pygame.K_BACKSPACE and self.changeable:
                        self.back_space_down = True
                        self.last_time = monotonic() - 0.1
            if event.has_event(pygame.KEYUP):
                key = event.event_datas[pygame.KEYUP].key
                if key == pygame.K_LEFT:
                    self.left_down = False
                elif key == pygame.K_RIGHT:
                    self.right_down = False
                elif key == pygame.K_BACKSPACE:
                    self.back_space_down = False
            if event.has_event(pygame.TEXTINPUT) and self.changeable:
                if self.cursor is not None:
                    if not self.show_select_rect or self.cursor == self.down_cursor:
                        self.show_select_rect = False
                        self.insert(event.event_datas[pygame.TEXTINPUT].text)
                    else:
                        self.replace(event.event_datas[pygame.TEXTINPUT].text)
                    if self._on_text_entry_func:
                        self._on_text_entry_func()
            t = monotonic()
            if t - self.last_time > 0.1:
                self.last_time = t
                if self.cursor is not None:
                    if self.left_down:
                        self.set_cursor_by_index(self.cursor - 1)
                    elif self.right_down:
                        self.set_cursor_by_index(self.cursor + 1)
                    elif self.back_space_down:
                        if not self.show_select_rect:
                            self.down_cursor = max(0, self.cursor - 1)
                        else:
                            self.last_time += 0.05
                        self.delete()

            self.update_cursor()
            self.draw(screen)


class EntryWithLabel(ui_base.uiBase):

    def __init__(self, pos, entry_size, text, dis, entry_bg_color=colors.windows_button_bg, show_string=None,
                 changeable=True, label_dict=None, entry_dict=None, parent=None, layer=0, tag='',
                 doDisplayUpdate=True):
        '''
        自带entry前提示标签的entry
        :param pos: 组件位置
        :param entry_size: 输入框尺寸
        :param text: 输入框前的提示文本
        :param dis: 标签和输入框之间的距离
        :param entry_bg_color: 输入框背景颜色
        :param show_string: 传递给 Entry 的字符显示宽度
        :param changeable: 是否允许编辑文本
        :param label_dict: 传递给 Label 的额外参数
        :param entry_dict: 传递给 Entry 的额外参数
        :param parent: 父级组件
        :param layer: 组件绘制顺序
        :param tag: 组件的字符串标识
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        '''
        ui_base.uiBase.__init__(self, pos, layer=layer, tag=tag, parent=parent,
                                doDisplayUpdate=doDisplayUpdate, do_ready=False)
        self.dis = dis
        if label_dict is None:
            label_dict = {}
        if entry_dict is None:
            entry_dict = {}
        label_obj = label.Label(None, text, (0, 0), align='left', **label_dict)
        entry_obj = Entry((label_obj.rect.width + self.dis, 0), entry_size, entry_bg_color, show_string=show_string,
                          changeable=changeable, **entry_dict)
        entry_obj.update_size()
        self.size = (label_obj.rect.width + self.dis + entry_obj.size[0],
                     max(label_obj.rect.height, entry_obj.size[1]))
        self.str_size = self.size
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self._is_ready = True
        self.update_position()
        self.label = label_obj
        self.entry = entry_obj
        self.label.set_parent(self)
        self.entry.set_parent(self)
        self._update_real_rect()

    def update(self, screen, mouse_, *args, **kwargs):
        if self._hide:
            return
        self.image.fill((0, 0, 0, 0))
        self.label.update(self.image)
        self.entry.update(self.image, mouse_)
        self.draw(screen)

    def destroy(self):
        for child in (getattr(self, 'label', None), getattr(self, 'entry', None)):
            if child is not None and not child._destroyed:
                child.destroy()
        return super().destroy()


if __name__ == '__main__':
    def test_entry():
        from mypgui import button, basic_res
        from tkinter import messagebox

        screen = pygame.display.set_mode((360, 150))
        screen.fill(colors.windows_bg_deep)
        pygame.display.set_caption('test for entry')
        but = button.Button(None, text='登录', pos=('mid', 'top+100'), size=(150, 32),
                            image=basic_res.window11_button_bg)
        el = EntryWithLabel(('mid', 'top+10'), (200, 32), '账户：', 20, changeable=True)
        # el.entry.set_text('傻逼')
        el2 = EntryWithLabel(('mid', 'top+50'), (200, 32), '密码：', 20, show_string='*')
        mouse_ = mouse.Mouse()
        clock = pygame.time.Clock()
        running = True

        @but.command()
        def land():
            r = el.entry.get_text()
            r1 = el2.entry.get_text()
            messagebox.showinfo('!', f'输入框测试成功!\n账号：{r}\n密码：{r1}')

        while running:
            event.update_event()
            event.handle_exit()
            mouse_.update()
            but.update(screen, mouse_)
            el.update(screen, mouse_)
            el2.update(screen, mouse_)
            clock.tick(60)
            pygame.display.flip()


    test_entry()
