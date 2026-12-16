import pygame

from mypgui import event, colors
from mypgui import label
from mypgui import ui_base


class BloodBar(ui_base.uiBase):
    def __init__(self, pos, size, blood, fg_color=colors.red, bg_color=colors.black, mid_color=colors.gray,
                 align='left', title='', show_text=True, text_config='', minute_speed=0.01, layer=0, tag='',
                 parent=None):
        '''
        :param pos: 血条位置
        :param size: 血条尺寸
        :param blood: 初始血量和最大血量
        :param fg_color: 当前血量条颜色
        :param bg_color: 血条背景颜色
        mid_color: None -> no mid color, otherwise mid color will be drawn in the middle layer of the bar
        :param mid_color: 延迟扣血显示层颜色，None 表示不显示
        :param align: 血量条对齐方向，可选 left 或 right
        :param title: 血条标题
        :param show_text: 是否显示当前血量文本
        :param text_config: 用于能被label.Label识别的文本配置字符串前缀
        :param minute_speed: 延迟扣血层每帧减少的最大血量比例
        :param layer: 组件绘制顺序
        :param tag: 组件的字符串标识
        :param parent: 父级组件
        '''
        ui_base.uiBase.__init__(self, pos, size, layer, tag, parent=parent)
        if align not in ('left', 'right'):
            raise ValueError('align must be left or right')
        self.now_blood = blood
        self.target_blood = blood
        self.max_blood = blood
        self.bg_color = bg_color
        self.mid_color = mid_color
        self.fg_color = fg_color
        self.show_text = show_text
        self.title = title
        self.align = align
        self.text_config = text_config
        self.minute_speed = minute_speed
        self.init_image()
        self.init_label()
        self.update_bar_position()

    def init_image(self):
        self.image = pygame.Surface(self.size, pygame.SRCALPHA)
        self.bg_image = self.image.copy()
        self.bg_rect = self.bg_image.get_rect()
        self.bg_image.fill(self.bg_color)
        if self.mid_color is not None:
            self.mid_image = self.image.copy()
            self.mid_rect = self.mid_image.get_rect()
            self.mid_image.fill(self.mid_color)
        self.fg_image = self.image.copy()
        self.fg_rect = self.fg_image.get_rect()
        self.fg_image.fill(self.fg_color)

    def init_label(self):
        if self.show_text:
            self.text_lab = label.Label(None, f'{self.text_config}{self.max_blood:.1f}/{self.max_blood:.1f}',
                                        pos=('mid', 'mid'), align='center', parent=self)
        else:
            self.text_lab = None
        self.title_lab = label.Label(None, self.title, pos=(0, 0), align='center')
        self._title_pos = None

    def set_title(self, title):
        self.title = title
        self.title_lab.set_text(self.title)
        self._title_pos = None

    def set_blood(self, blood):
        self.now_blood = blood
        self.target_blood = blood
        self.max_blood = blood
        self.update_blood(self.target_blood)

    def update_blood(self, blood):
        self.target_blood = blood
        if self.now_blood < self.target_blood:
            self.now_blood = self.target_blood
        self.fg_image = self.update_blood_image(self.fg_color, self.target_blood)
        self.fg_rect = self.fg_image.get_rect()
        self.update_bar_position()
        if self.show_text:
            self.text_lab.set_text(f'{self.text_config}{self.target_blood:.1f}/{self.max_blood:.1f}')

    def update_blood_image(self, color, blood):
        if self.max_blood <= 0:
            ratio = 0
        else:
            ratio = max(0.0, min(1.0, blood / self.max_blood))
        width = int(self.size[0] * ratio)
        _image = pygame.Surface((width, self.size[1]), pygame.SRCALPHA)
        _image.fill(color)
        return _image

    def update_mid_layer(self):
        if self.mid_color is not None:
            if self.now_blood > self.target_blood:
                self.now_blood = max(self.target_blood,
                                     self.now_blood - self.max_blood * self.minute_speed)
            else:
                self.now_blood = self.target_blood
            self.mid_image = self.update_blood_image(self.mid_color, self.now_blood)
            self.mid_rect = self.mid_image.get_rect()
            self.update_bar_position()

    def update_bar_position(self):
        if self.align == 'left':
            self.fg_rect.x = 0
            self.bg_rect.x = 0
            if self.mid_color is not None:
                self.mid_rect.x = 0
        else:
            self.fg_rect.x = self.size[0] - self.fg_rect.width
            self.bg_rect.x = 0
            if self.mid_color is not None:
                self.mid_rect.x = self.size[0] - self.mid_rect.width

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self.init_image()
        self.fg_image = self.update_blood_image(self.fg_color, self.target_blood)
        self.fg_rect = self.fg_image.get_rect()
        if self.mid_color is not None:
            self.mid_image = self.update_blood_image(self.mid_color, self.now_blood)
            self.mid_rect = self.mid_image.get_rect()
        self.rect.size = self.size
        self.update_position(screen)
        self.update_bar_position()
        if self.show_text:
            self.text_lab.update_label_position()

    def update(self, screen, *args):
        if self._hide:
            return
        resized = event.has_event(pygame.VIDEORESIZE)
        if resized:
            self._when_window_resize_func(screen)
        self.update_mid_layer()
        self.image.fill((0, 0, 0, 0))
        self.image.blit(self.bg_image, self.bg_rect)
        if self.mid_color is not None:
            self.image.blit(self.mid_image, self.mid_rect)
        self.image.blit(self.fg_image, self.fg_rect)
        if self.show_text:
            self.text_lab.draw(self.image)
        title_pos = (self.rect.centerx, self.rect.y - 30)
        if title_pos != self._title_pos:
            self.title_lab.set_position(title_pos)
            self._title_pos = title_pos
        self.title_lab.draw(screen)
        if resized:
            previous = self._do_resize
            self._do_resize = False
            self.draw(screen)
            self._do_resize = previous
        else:
            self.draw(screen)
