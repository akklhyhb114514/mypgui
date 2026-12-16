import pygame

from mypgui import event, colors
from mypgui import frame
from mypgui import scroll_button


class Container(frame.Frame):

    def __init__(self, pos, size, total_size, bg_color=colors.white, layer=0, tag='', show_scroll=(True, True),
                 scroll_pos=(('right', 0), (0, 'bottom')), scroll_size=((10, 'height'), ('width-10', 10)),
                 scroll_image=(None, None), scroll_fg=(colors.gray, colors.gray),
                 scroll_bg=(colors.white, colors.white), parent=None, doDisplayUpdate=True):
        """
        此功能已暂时被Menu替代!
        :param pos:
        :param size: 可视区域尺寸
        :param total_size: 可滚动内容的总尺寸
        :param bg_color: 内容背景颜色
        :param layer: 组件绘制顺序
        :param tag: str
        :param show_scroll: 是否显示纵向和横向滚动条，顺序为 (y, x)
        :param scroll_pos: 纵向和横向滚动条位置
        :param scroll_size: 纵向和横向滚动条尺寸
        :param scroll_image: 纵向和横向滚动条按钮图片
        :param scroll_fg: 纵向和横向滚动条前景色
        :param scroll_bg: 纵向和横向滚动条背景色
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制后是否立即更新显示区域
        """
        frame.Frame.__init__(self, pos, size, layer=layer, tag=tag, parent=parent,
                             doDisplayUpdate=doDisplayUpdate)
        self.show_scroll = show_scroll
        self.bg_color = bg_color
        self.image_pos = [0, 0]
        self.total_size = total_size
        self.total_image = pygame.Surface(total_size).convert_alpha()
        self.total_image.fill(self.bg_color)
        self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
        self.image.fill(self.bg_color)
        self.image_rect = pygame.Rect(0, 0, self.size[0], self.size[1])
        self.scroll_button_x = None
        self.scroll_button_y = None
        self.scroll_pos = scroll_pos
        self.scroll_size = scroll_size
        self.scroll_image = scroll_image
        self.scroll_fg = scroll_fg
        self.scroll_bg = scroll_bg
        self.mouse_in = False
        if self.show_scroll[0]:
            self.scroll_button_y = scroll_button.ScrollButton(
                self.scroll_pos[0], self.scroll_size[0], self.total_size[1], 1, self.scroll_image[0],
                scroll_fg[0], scroll_bg[0], tag='y', view_size=self.size
            )
            self.add(self.scroll_button_y)
            self.scroll_button_y.set_length(self.total_size[1])
        if self.show_scroll[1]:
            self.scroll_button_x = scroll_button.ScrollButton(
                self.scroll_pos[1], self.scroll_size[1], self.total_size[0], 0, self.scroll_image[1],
                scroll_fg[1], scroll_bg[1], tag='x', trace_mouse_wheel=False, view_size=self.size
            )
            self.add(self.scroll_button_x)
            self.scroll_button_x.set_length(self.total_size[0])

    def _render_content(self):
        self.image.fill(self.bg_color)
        if self.total_image is None:
            return
        area = pygame.Rect(self.image_pos[0], self.image_pos[1], self.size[0], self.size[1])
        area = area.clip(self.total_image.get_rect())
        if area.width > 0 and area.height > 0:
            self.image.blit(self.total_image, (area.x - self.image_pos[0], area.y - self.image_pos[1]), area)

    def set_image_pos(self, pos):
        max_x = max(0, self.total_size[0] - self.size[0])
        max_y = max(0, self.total_size[1] - self.size[1])
        x = max(0, min(int(pos[0]), max_x))
        y = max(0, min(int(pos[1]), max_y))
        self.image_pos = [x, y]
        self.image_rect = pygame.Rect(x, y, self.size[0], self.size[1])
        self._render_content()

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self.rect.size = self.size
        self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
        self.image.fill(self.bg_color)
        self.update_position(screen)
        if self.scroll_button_x is not None:
            self.scroll_button_x.set_view_size(self.size)
        if self.scroll_button_y is not None:
            self.scroll_button_y.set_view_size(self.size)
        self.set_image_pos(self.image_pos)
        self.refresh_children_rects()

    def update(self, screen, mouse, *args, **kwargs):
        if self._hide:
            return
        if event.has_event(pygame.VIDEORESIZE):
            self._when_window_resize_func(screen)
        if self.scroll_button_x is not None:
            self.scroll_button_x.update(self.image, mouse)
        if self.scroll_button_y is not None:
            self.scroll_button_y.update(self.image, mouse)
        x = int(self.scroll_button_x.get_pos()) if self.scroll_button_x is not None else self.image_pos[0]
        y = int(self.scroll_button_y.get_pos()) if self.scroll_button_y is not None else self.image_pos[1]
        self.set_image_pos((x, y))
        if self.scroll_button_x is not None and not self.scroll_button_x._hide:
            self.scroll_button_x.blit_to(self.image)
        if self.scroll_button_y is not None and not self.scroll_button_y._hide:
            self.scroll_button_y.blit_to(self.image)
        self.draw(screen)


def test():
    from mypgui import mouse
    pygame.init()
    screen = pygame.display.set_mode((500, 500), pygame.RESIZABLE)
    pygame.display.set_caption('test for container')
    m = mouse.Mouse()
    con = Container((0, 0), (450, 450), (1000, 1000))
    while True:
        event.update_event()
        e = event.get_event()
        if pygame.QUIT in e:
            pygame.quit()
            break
        con.update(screen, m)
        pygame.display.update()


if __name__ == '__main__':
    test()
