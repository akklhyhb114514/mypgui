# 滑动按钮和滑动槽
# 可用于Text或Container(即将到来)的滑动
# v2.0 2026/12/16

import pygame

from mypgui import button
from mypgui import colors
from mypgui import event
from mypgui import frame


class ScrollButton(frame.Frame):

    def __init__(self, pos, size, total_length, ais=1, button_image=None, fg_color=colors.gray,
                 bg_color=colors.transparent, tag='',
                 layer=0, trace_mouse_wheel=True, view_size=None):
        """
        :param pos: 滚动条位置
        :param size: 可以是字符串，详见ui_base.py
        :param total_length: 单位:px
        :param ais: 滚动方向，0 为横向，1 为纵向
        :param button_image: 按钮图片；提供时使用图片原始尺寸，可大于滚动条宽度/高度
        :param fg_color: 滚动按钮颜色
        :param bg_color: 滚动条背景颜色
        :param tag: str
        :param layer: 滚动条绘制顺序
        :param trace_mouse_wheel: 是否响应鼠标滚轮
        :param view_size: 内容视口尺寸；默认与滚动条轨道对应轴尺寸相同
        """
        frame.Frame.__init__(self, pos=pos, size=size, bg_color=bg_color, layer=layer, tag=tag)
        self.total_length = total_length
        self.ais = ais
        self.view_size = view_size
        self.type = 'mypgui.scroll_button'
        self.fg_color = fg_color
        self.button_image = button_image
        self._button_image_size = None
        self.now_pos = 0
        self.button_down = False
        self.trace_mouse_wheel = trace_mouse_wheel
        self._on_wheeling_func = None
        self._canvas_pad_x = 0
        self._canvas_pad_y = 0
        self._scratch = pygame.Surface((1, 1), pygame.SRCALPHA)
        size = self._thumb_size()
        self.button = button.Button(None, (0, 0), size, image=self.button_image, bg_color=self.fg_color,
                                    layer=self.layer + 1,
                                    tag='button', depth=0.5)
        self.button.set_do_resize(False)
        self.add(self.button)
        self._update_canvas()
        self._clamp_now_pos()

        @self.button.command()
        def button_click():
            self.button_down = True

    def _image_surface_size(self):
        if self._button_image_size is not None:
            return self._button_image_size
        if isinstance(self.button_image, pygame.Surface):
            self._button_image_size = self.button_image.get_size()
            return self._button_image_size
        if isinstance(self.button_image, str):
            try:
                self._button_image_size = pygame.image.load(self.button_image).get_size()
                return self._button_image_size
            except (FileNotFoundError, pygame.error):
                return None
        return None

    def _view_length(self):
        if self.view_size is not None and self.view_size[self.ais] is not None:
            return self.view_size[self.ais]
        return self.size[self.ais]

    def set_view_size(self, view_size):
        self.view_size = view_size
        self._clamp_now_pos()
        self.update_button_positon()

    def _update_canvas(self):
        if not hasattr(self, 'button') or self.button is None:
            return
        w, h = int(round(self.size[0])), int(round(self.size[1]))
        bw, bh = self.button.rect.size
        if self.ais:
            bx = (w - bw) // 2
            min_x, max_x = min(0, bx), max(w, bx + bw)
            min_y, max_y = 0, max(h, bh)
        else:
            by = (h - bh) // 2
            min_x, max_x = 0, max(w, bw)
            min_y, max_y = min(0, by), max(h, by + bh)
        self._canvas_pad_x = -min_x
        self._canvas_pad_y = -min_y
        canvas_size = (max(1, max_x - min_x), max(1, max_y - min_y))
        self.image = pygame.Surface(canvas_size, pygame.SRCALPHA).convert_alpha()
        self.image.fill((0, 0, 0, 0))
        self.update_button_positon()

    def blit_to(self, target):
        return target.blit(self.image, (int(round(self.rect.x)) - self._canvas_pad_x,
                                        int(round(self.rect.y)) - self._canvas_pad_y))

    def set_parent(self, parent):
        super().set_parent(parent)
        if hasattr(self, 'button') and self.button is not None:
            self.rect.size = self.size
            self.button.set_size(self._thumb_size())
            self._update_canvas()

    def _thumb_size(self):
        image_size = self._image_surface_size()
        if image_size is not None:
            return (max(1, image_size[0]), max(1, image_size[1]))
        view = self._view_length()
        total = max(1, self.total_length, view, 1)
        if self.ais:
            return (self.size[0], max(5, self.size[1] * min(view, total) / total))
        return (max(5, self.size[0] * min(view, total) / total), self.size[1])

    def _scroll_range(self):
        return max(0.0, self.total_length - self._view_length())

    def _clamp_now_pos(self):
        self.now_pos = min(max(0.0, self.now_pos), self._scroll_range())
        return self.now_pos

    def set_length(self, length):
        if length < self._view_length():
            self.total_length = self._view_length()
        else:
            self.total_length = length
        self._clamp_now_pos()
        self.button.set_size(self._thumb_size())
        self._update_canvas()

    def set_size(self, size, screen=None):
        self.str_size = size
        self.update_size(screen)
        if self.total_length < self._view_length():
            self.total_length = self._view_length()
        self._clamp_now_pos()
        self.rect.size = self.size
        self.button.set_size(self._thumb_size())
        self._update_canvas()

    def roll(self, y):
        self.update_now_pos(y)

    def _update_size(self, screen):
        self.update_size(screen)
        self.rect.size = self.size
        if self.total_length < self._view_length():
            self.total_length = self._view_length()
        self._clamp_now_pos()
        self.button.set_size(self._thumb_size())
        self._update_canvas()

    def when_wheeling(self):
        # 提供事件监听函数
        def decorator(func):
            self._on_wheeling_func = func
            return func

        return decorator

    def _is_wheel_in_target(self, mouse):
        if self.is_mouse_in(mouse):
            return True
        parent = self.parent
        return bool(parent is not None and hasattr(parent, 'is_mouse_in') and parent.is_mouse_in(mouse))

    def get_pos(self):
        """
        获取总长度的绝对位置
        :return: int
        """
        return self.now_pos

    def update_button_positon(self):
        if not hasattr(self, 'button') or self.button is None:
            return
        w, h = int(round(self.size[0])), int(round(self.size[1]))
        bw, bh = self.button.rect.size
        button_axis = bh if self.ais else bw
        travel = max(0.0, self.size[self.ais] - button_axis)
        scroll_range = self._scroll_range()
        self.now_pos = min(max(0.0, self.now_pos), scroll_range)
        ratio = 0 if scroll_range <= 0 else self.now_pos / scroll_range
        pos = ratio * travel
        if self.ais:
            self.button.set_position(((w - bw) / 2, pos))
        else:
            self.button.set_position((pos, (h - bh) / 2))

    def update_now_pos(self, pos):
        """
        :param pos: 将鼠标移动的绝对距离等比例转化为实际移动距离
        :return: None
        """
        if self.total_length <= 0 or self._view_length() <= 0:
            return
        if not hasattr(self, 'button') or self.button is None:
            return
        button_axis = self.button.rect.size[1 if self.ais else 0]
        travel = max(0.0, self.size[self.ais] - button_axis)
        scroll_range = self._scroll_range()
        if scroll_range <= 0 or travel <= 0:
            self.now_pos = 0
            self.update_button_positon()
            return
        self.now_pos += pos * scroll_range / travel
        self.now_pos = min(scroll_range, max(0, self.now_pos))
        self.update_button_positon()

    def _draw(self, screen, mouse):
        pad_x, pad_y = self._canvas_pad_x, self._canvas_pad_y
        self.image.fill((0, 0, 0, 0))
        self.image.fill(self.bg_color,
                        pygame.Rect(pad_x, pad_y, int(round(self.size[0])), int(round(self.size[1]))))
        if self.button is not None:
            self.button.update(self._scratch, mouse)
            if not self.button._hide:
                self.image.blit(self.button.image,
                                (pad_x + self.button.rect.x, pad_y + self.button.rect.y))
        draw_rect = self.blit_to(screen)
        if self.doDisplayUpdate and screen is pygame.display.get_surface():
            pygame.display.update(draw_rect)

    def update(self, screen, mouse, *args, **kwargs):
        if not self._hide:
            e = event.get_event()
            if pygame.VIDEORESIZE in e:
                self._update_size(screen)
                self.update_position(screen)
            if pygame.MOUSEBUTTONDOWN in e:
                self.mouse.rect.x = mouse.rect.x - self.rect.x
                self.mouse.rect.y = mouse.rect.y - self.rect.y
            if pygame.MOUSEMOTION in e:
                if self.button_down:
                    if self.ais:
                        self.update_now_pos(- self.mouse.rect.y + mouse.rect.y - self.rect.y)
                    else:
                        self.update_now_pos(- self.mouse.rect.x + mouse.rect.x - self.rect.x)
                self.mouse.rect.x = mouse.rect.x - self.rect.x
                self.mouse.rect.y = mouse.rect.y - self.rect.y
            if pygame.MOUSEBUTTONUP in e:
                if self.button_down:
                    self.button_down = False
            if pygame.MOUSEWHEEL in e:
                if self.trace_mouse_wheel and self._is_wheel_in_target(mouse):
                    self.update_now_pos(- event.event_datas[pygame.MOUSEWHEEL].y * 20)
                    if self._on_wheeling_func is not None:
                        self._on_wheeling_func()
            self._draw(screen, mouse)

    def show(self):
        self._hide = False
        self.update_button_positon()


if __name__ == '__main__':
    def test():
        from mypgui import mouse
        import sys
        pygame.init()
        screen = pygame.display.set_mode((300, 300), pygame.RESIZABLE)
        pygame.display.set_caption('test for scroll_button')
        m = mouse.Mouse()
        sc_but_y = ScrollButton(('right', 0), (10, 'height-10'), 1000, 1, None, colors.gray, colors.white)
        sc_but_x = ScrollButton((10, 'bottom'), ('width-20', 10), 1000, 0, None, colors.gray, colors.white)
        while True:
            event.update_event()
            e = event.get_event()
            if pygame.QUIT in e:
                pygame.quit()
                sys.exit(0)
            if pygame.MOUSEMOTION in e:
                m.update_pos(pygame.mouse.get_pos())
            sc_but_y.update(screen, m)
            sc_but_x.update(screen, m)
            pygame.display.update()


    test()
