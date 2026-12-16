import pygame

from mypgui import mouse as mse
from mypgui import ui_base, event, colors


class Frame(ui_base.uiBase):

    def __init__(self, pos, size=None, bg_color=colors.transparent, layer=0, tag='', parent=None, doDisplayUpdate=True):
        """
        :param pos: (x:int|str(mid表示居中;right表示右边;left表示左边),
                     y:int|str(mid表示居中;buttom表示底部;top表示顶部))
        :param size: size为None时,Frame仅作为管理器或分类器使用
        :param bg_color: Frame背景颜色
        :param layer: Frame绘制顺序
        :param tag: str
        """
        ui_base.uiBase.__init__(self, pos, size, layer, tag, parent=parent, doDisplayUpdate=doDisplayUpdate, do_ready=bool(size))
        self.bg_color = bg_color
        if size is not None:
            self.image.fill(self.bg_color)
            self.image_copy = self.image.copy()
        else:
            self.rect = pygame.Rect(0, 0, 0, 0)
            self.real_rect = self.rect.copy()
        self.type = 'mypgui.frame'
        self.sons = {}
        self.son_list = []
        self.mouse = mse.Mouse()
        self._hide = False
        

    def add(self, *sons):
        """
        添加子元素
        :param son: 可以是Button,Label,Frame甚至是ButtonGroup和LabelGroup
        :return:
        """
        for son in sons:
            if son._destroyed:
                raise ValueError('cannot add a destroyed component')
            if son.tag in self.sons.keys():
                raise Exception(f'{son.tag} is already in {self.tag}')
            self.sons[son.tag] = son
            self.son_list.append(son)
            self.son_list.sort(key=lambda item: item.layer)
            son.set_parent(self)

    def find(self, name):
        if name not in self.sons:
            raise Exception(f'{name} not found')
        return self.sons[name]

    def delete(self, name):
        """
        将会从内存中删除子对象
        :param name:
        :return:
        """
        if name not in self.sons:
            raise Exception(f'{name} not found')
        return self.sons[name].destroy()

    def remove(self, son):
        """从 Frame 中解绑组件，但不销毁组件。"""
        tag = son if isinstance(son, str) else getattr(son, 'tag', None)
        current = self.sons.pop(tag, None)
        if current is None:
            return None
        if current in self.son_list:
            self.son_list.remove(current)
        if getattr(current, 'parent', None) is self:
            current.parent = None
        return current

    def refresh_children_rects(self):
        """父组件移动/缩放后更新所有后代组件的绝对碰撞矩形。"""
        for son in list(self.son_list):
            if getattr(son, '_destroyed', False):
                continue
            if hasattr(son, '_update_real_rect'):
                son._update_real_rect()
            refresh = getattr(son, 'refresh_children_rects', None)
            if callable(refresh):
                refresh()

    def draw(self, screen):
        if self._hide:
            return
        if self.size:
            self.update_position(screen)
            # 子组件已在 update() 中合成到 image，这里只输出最终图层。
            draw_rect = screen.blit(self.image, self.rect.move(self.draw_delta))
            self.display_update(screen, draw_rect)
        else:
            # 无尺寸 Frame 只负责把子组件直接绘制到目标屏幕。
            dirty_rect = None
            offset_x = self.rect.x + self.draw_delta[0]
            offset_y = self.rect.y + self.draw_delta[1]
            resize_event = event.has_event(pygame.VIDEORESIZE)
            for son in list(self.son_list):
                if not son._hide:
                    if (resize_event and hasattr(son, '_when_window_resize_func')
                            and (getattr(son, 'size', None) is not None
                                 or getattr(son, 'str_size', None) is not None)):
                        son._when_window_resize_func(screen)
                    draw_x = son.rect.x + son.draw_delta[0] + offset_x
                    draw_y = son.rect.y + son.draw_delta[1] + offset_y
                    draw_rect = screen.blit(son.image, (draw_x, draw_y))
                    if son.doDisplayUpdate:
                        dirty_rect = draw_rect.copy() if dirty_rect is None else dirty_rect.union(draw_rect)
            if dirty_rect is not None and screen is pygame.display.get_surface():
                pygame.display.update(dirty_rect)

    def draw_image(self, screen):
        '''
        重写update时跳过重复绘制子元素的操作
        :param screen:
        :return:
        '''
        if self.size and not self._hide:
            self.update_position(screen)
            draw_rect = screen.blit(self.image, self.rect.move(self.draw_delta))
            self.display_update(screen, draw_rect)

    def transform_mouse_position(self, mouse):
        offset_x, offset_y = self.get_absolute_offset()
        rect = getattr(self, 'rect', None)
        if rect is not None:
            offset_x += rect.x
            offset_y += rect.y
        self.mouse.rect.x = mouse.rect.x - offset_x
        self.mouse.rect.y = mouse.rect.y - offset_y

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        if self.size:
            self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
            self.image.fill(self.bg_color)
            self.image_copy = self.image.copy()
            self.rect.size = self.size
        self.update_position(screen)
        self.refresh_children_rects()

    def set_position(self, pos, screen=None):
        super().set_position(pos, screen)
        self.refresh_children_rects()

    def update(self, screen, mouse):
        if not self._hide:
            if event.has_event(pygame.VIDEORESIZE):
                if self.size:
                    self._when_window_resize_func(screen)
                else:
                    self.update_position(screen)
            self.transform_mouse_position(mouse)
            if event.has_event(pygame.MOUSEBUTTONDOWN) and event.is_mouse_button_down():
                for son in reversed(list(self.son_list)):
                    if (not son._hide and callable(getattr(son, 'is_clicked', None))
                            and son.is_mouse_in(mouse)):
                        event.set_mouse_target(son, son.layer)
                        break
            if self.size:
                self.image.blit(self.image_copy, (0, 0))
                for son in list(self.son_list):
                    if not son._hide:
                        son.update(self.image, mouse)
                self.draw(screen)
            else:
                for son in list(self.son_list):
                    if not son._hide:
                        son.update(screen, mouse)
