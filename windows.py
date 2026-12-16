# 最好最全的window模块
# v3.3 for 五子棋2.0 2025/6/14
import sys

import pygame

from mypgui import button, mouse as mse
from mypgui import colors, event, basic_res
from mypgui import paragraph, label, font

pygame.init()

# constants
close_button_background = pygame.Surface((18, 18))
close_button_background.fill(colors.red)
min_button_background = pygame.Surface((18, 18))
min_button_background.fill(colors.windows_head_bg)
title_bar_height = 32

# basic_font = pygame.font.match_font('microsoftyaheiui')
fonted_font = pygame.font.Font(font.default_font_path, 15)


class basicWindow(pygame.sprite.Sprite):

    def __init__(self, size, position, title='New Window', model='000000', bg_color=colors.windows_bg_light, tag='',
                 move_range=None, release=False):
        """
        :param size: 窗口尺寸
        :param position: 窗口位置
        :param title: 窗口标题
        :param model: 能否缩放、能否拖动、能否最大化、能否最小化、能否关闭、隐藏边框
        :param bg_color: 窗口背景颜色
        :param tag: str
        :param move_range: 窗口可移动范围
        :param release: 关闭时是否保留窗口对象
        """
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        self.position = position
        self.title = title
        self.tag = tag
        self.model = model
        self.bg_color = bg_color
        self.button_group = button.buttonGroup()
        self.label_group = label.labelGroup()
        self.mouse = mse.Mouse()
        self.is_move = False
        self.hided = False
        self.button_min = None
        self.button_max = None
        self.button_close = None
        self.move_range = move_range
        self.release = release
        if not self.tag:
            self.tag = str(id(self))

        self.build_background()

    def build_background(self):
        self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
        self.image.fill(self.bg_color)
        if self.model[5] == '0':
            pygame.draw.rect(self.image, colors.windows_head_bg, (0, 0, self.size[0], title_bar_height))
        if self.model[4] == '0' and self.model[5] == '0':
            self.button_close = button.Button(self.button_group, ('right - 1', 1), (title_bar_height, title_bar_height),
                                              text=f' $fmc {colors.white} $~ 24 $~ 1 $str ×',
                                              image=close_button_background,
                                              tag='close_window')
            self.button_close.set_parent(self)
        if self.model[3] == '0' and self.model[5] == '0':
            self.button_min = button.Button(self.button_group, ('right - 20', 1), (title_bar_height, title_bar_height),
                                            text=f' $fmc {colors.black} $~ 24 $str —', image=min_button_background,
                                            tag='min_window')
            self.button_min.set_parent(self)
        if self.model[2] == '0' and self.model[5] == '0':
            self.button_max = button.Button(self.button_group, ('right - 40', 1), (title_bar_height, title_bar_height),
                                            text=f' $fmc {colors.black} $~ 24 $str □', image=min_button_background,
                                            tag='max')
            self.button_max.set_parent(self)
        self.lab_title = label.Label(self.label_group, f' $fmc {colors.black} $~ 18 $str {self.title}', (10, 2),
                                     colors.windows_head_bg, align='left', tag='title')
        self.lab_title.set_parent(self)
        self.rect = self.image.get_rect()
        pygame.draw.rect(self.image, colors.windows_bg_wl, self.rect, 1)
        self.rect.x, self.rect.y = self.position[0], self.position[1]

        if self.button_close:
            @self.button_close.command()
            def close_window():
                self.hided = True
                if not self.release:
                    self.button_group.del_all()
                    self.kill()
        if self.button_min:
            @self.button_min.command()
            def min_window():
                self.hided = True
        self.refresh_children_rects()

    def refresh_children_rects(self):
        """窗口移动或初始化后同步子组件的局部位置和绝对碰撞矩形。"""
        for son in list(self.button_group.son_list):
            if not getattr(son, '_destroyed', False):
                son.update_position(self.image)
        for son in list(self.label_group.son_list):
            if getattr(son, '_destroyed', False):
                continue
            if hasattr(son, 'update_label_position'):
                son.update_label_position(self.image)
            elif hasattr(son, 'update_paragraph_position'):
                son.update_paragraph_position(self.image)
            else:
                son.update_position(self.image)

    def redraw_background(self):
        self.image.fill(self.bg_color, (1, title_bar_height, self.size[0] - 2, self.size[1] - title_bar_height - 2))

    def update(self, screen, mouse):
        if not self.hided:
            if event.has_event(pygame.MOUSEBUTTONDOWN):
                if self.rect.left <= mouse.rect.x <= self.rect.right and self.rect.top <= mouse.rect.y <= self.rect.top + title_bar_height:
                    self.is_move = True
                else:
                    self.is_move = False
            elif event.has_event(pygame.MOUSEBUTTONUP):
                self.is_move = False
            if self.is_move and self.model[1] == '0':
                self.rect.x += mouse.rect.x - self.mouse.rect.x - self.rect.x
                self.rect.y += mouse.rect.y - self.mouse.rect.y - self.rect.y
                self.update_move_range()
            self.mouse.rect.x, self.mouse.rect.y = mouse.rect.x - self.rect.x, mouse.rect.y - self.rect.y
            self.redraw_background()
            self.refresh_children_rects()
            self.button_group.update(self.image, mouse)
            self.label_group.update(self.image)
            self.draw(screen)

            pygame.display.update(self.rect)

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def hide(self):
        self.hided = True
        self.is_move = False

    def show(self):
        self.hided = False

    def update_move_range(self):
        if self.move_range:
            self.rect.x = max(self.move_range[0],
                              min(self.move_range[2], self.rect.x + self.rect.size[0]) - self.rect.size[0])
            self.rect.y = max(self.move_range[1],
                              min(self.move_range[3], self.rect.y + self.rect.size[1]) - self.rect.size[1])


class informationWindow(basicWindow):

    def __init__(self, size, position, title='Information', information='', tag='', move_range=None):
        """
        :param size: 窗口尺寸
        :param position: 窗口位置
        :param title: 窗口标题
        :param information: 窗口中显示的信息
        :param tag: 窗口的字符串标识
        :param move_range: 窗口可移动范围
        """
        super().__init__(size, position, title, '101100', tag=tag, move_range=move_range, release=True)
        self.information = information
        self.inf_lab = paragraph.Paragraph(self.label_group, f'{self.information}',
                                           (10, title_bar_height + 10), colors.windows_bg_light, 'left', 'information')
        self.yes_but = button.Button(self.button_group, ('mid', 'bottom - 10'), (96, 32),
                                     text=f' $fmc {colors.black} $~ 18 $str 确定', tag='yes',
                                     image=basic_res.window11_button_bg)
        self.yes_but.set_parent(self)
        self.inf_lab.set_parent(self)
        self.running = True
        self._on_yes_func = None
        self.screen = None

        @self.yes_but.command()
        def yes():
            self.running = False
            if self._on_yes_func:
                self._on_yes_func()

    def run(self, screen, mouse):
        self.screen = screen.copy()
        self.running = True
        self.hided = False
        while self.running:
            event.update_event()
            if pygame.QUIT in event.current_event:
                self.running = False
                pygame.quit()
                sys.exit(0)
            if event.has_event(pygame.MOUSEBUTTONDOWN):
                if self.rect.left <= mouse.rect.x <= self.rect.right and self.rect.top <= mouse.rect.y <= self.rect.top + title_bar_height:
                    self.is_move = True
                else:
                    self.is_move = False
            if event.has_event(pygame.MOUSEBUTTONUP):
                self.is_move = False
            if event.has_event(pygame.MOUSEMOTION):
                mouse.update_pos(pygame.mouse.get_pos())
            if self.is_move and self.model[1] == '0':
                self.rect.x += mouse.rect.x - self.mouse.rect.x - self.rect.x
                self.rect.y += mouse.rect.y - self.mouse.rect.y - self.rect.y
                self.update_move_range()
            self.mouse.rect.x, self.mouse.rect.y = mouse.rect.x - self.rect.x, mouse.rect.y - self.rect.y

            self.redraw_background()
            screen.blit(self.screen, (0, 0))

            self.refresh_children_rects()
            self.button_group.update(self.image, mouse)
            if self.hided or not self.running:
                self.running = False
                break
            self.label_group.update(self.image)
            self.draw(screen)

            pygame.display.update()
        self.hided = True
        if self.screen is not None:
            screen.blit(self.screen, (0, 0))
            pygame.display.update()

    def update_information(self, text):
        self.information = text
        self.inf_lab.update_text(text)

    def command(self, *args, **kwargs):
        # 使用装饰器修饰此函数
        def decorator(func):
            self._on_yes_func = func
            return func

        return decorator


class questionWindow(basicWindow):

    def __init__(self, size, position, title='?', question='', tag='', move_range=None):
        """
        :param size: 窗口尺寸
        :param position: 窗口位置
        :param title: 窗口标题
        :param question: 窗口中显示的问题
        :param tag: 窗口的字符串标识
        :param move_range: 窗口可移动范围
        """
        super().__init__(size, position, title, '101100', tag=tag, move_range=move_range, release=True)
        self.question = question
        self.inf_lab = paragraph.Paragraph(self.label_group, f'{self.question}', (10, title_bar_height + 10),
                                           colors.windows_bg_light, 'left', 'information')
        self.yes_but = button.Button(self.button_group, ('mid-70', 'bottom - 10'), (96, 32),
                                     text=f' $fmc {colors.black} $~ 18 $str 确定', tag='yes',
                                     image=basic_res.window11_button_bg)
        self.no_but = button.Button(self.button_group, ('mid+70', 'bottom - 10'), (96, 32),
                                    text=f' $fmc {colors.black} $~ 18 $str 取消', tag='no',
                                    image=basic_res.window11_button_bg)
        self.inf_lab.set_parent(self)
        self.yes_but.set_parent(self)
        self.no_but.set_parent(self)
        self.running = True
        self._on_yes_func = None
        self._on_no_func = None

        self.res = False
        self.screen = None

        @self.yes_but.command()
        def yes():
            self.running = False
            self.res = True
            if self._on_yes_func:
                self._on_yes_func()

        @self.no_but.command()
        def no():
            self.running = False
            self.res = False
            if self._on_no_func:
                self._on_no_func()

        @self.button_close.command()
        def close_window():
            self.hided = True
            self.res = False
            self.running = False
            if self._on_no_func:
                self._on_no_func()
            if not self.release:
                self.button_group.del_all()
                self.kill()

    def update_question(self, text):
        self.question = text
        self.inf_lab.update_text(text)

    def command_yes(self, *args, **kwargs):
        def decorator(func):
            self._on_yes_func = func
            return func

        return decorator

    def command_no(self, *args, **kwargs):
        def decorator(func):
            self._on_no_func = func
            return func

        return decorator

    def get_res(self) -> bool:
        return self.res

    def run(self, screen, mouse):
        self.show()
        self.screen = screen.copy()
        self.running = True
        self.res = False
        while self.running:
            event.update_event()
            if pygame.QUIT in event.current_event:
                self.running = False
                pygame.quit()
                sys.exit(0)
            if event.has_event(pygame.MOUSEBUTTONDOWN):
                if self.rect.left <= mouse.rect.x <= self.rect.right and self.rect.top <= mouse.rect.y <= self.rect.top + title_bar_height:
                    self.is_move = True
                else:
                    self.is_move = False
            if event.has_event(pygame.MOUSEBUTTONUP):
                self.is_move = False
            if event.has_event(pygame.MOUSEMOTION):
                mouse.update_pos(pygame.mouse.get_pos())
                if self.is_move and self.model[1] == '0':
                    self.rect.x += mouse.rect.x - self.mouse.rect.x - self.rect.x
                    self.rect.y += mouse.rect.y - self.mouse.rect.y - self.rect.y
                    self.update_move_range()
            self.mouse.rect.x, self.mouse.rect.y = mouse.rect.x - self.rect.x, mouse.rect.y - self.rect.y

            self.redraw_background()
            screen.blit(self.screen, (0, 0))

            self.refresh_children_rects()
            self.button_group.update(self.image, mouse)
            if self.hided or not self.running:
                self.running = False
                break
            self.label_group.update(self.image)
            self.draw(screen)

            pygame.display.update()
        self.hided = True
        if self.screen is not None:
            screen.blit(self.screen, (0, 0))
            pygame.display.update()
        return self.res
