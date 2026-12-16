# 所有ui组件的基类
# v3.0 2026/12/16
# 现在uiBase只负责管理image和rect，所有对image的重新定义都要用uiBase操作
import ast

import pygame

from mypgui import event
# from mypgui import ui_group

_LAYOUT_EXPR_CACHE = {}


def _can_ui_remove(parent):
    """只有 Frame/uiGroup 这类容器才提供单参数 remove(component)。"""
    return (parent is not None and hasattr(parent, 'sons') and hasattr(parent, 'son_list')
            and callable(getattr(parent, 'remove', None)))


class uiBase(pygame.sprite.Sprite):

    def __init__(self, pos, size=None, layer=0, tag='', parent=None, doDisplayUpdate=True, do_ready=True):
        """
        所有ui组件的基类
        警告：请先初始化pygame并创建screen!
        :param pos: (x:int|str(mid表示居中;right表示右边;left表示左边),
                     y:int|str(mid表示居中;bottom表示底部;top表示顶部))
        :param size: (x:int|str(mid表示中间;width表示宽度;height表示高度),
                  y:int|str(mid表示中间;width表示宽度;height表示高度))
        :param layer: 组件在屏幕上的绘制顺序
        :param tag: str
        :param parent: 父级组件
        :param doDisplayUpdate: 绘制组件后是否立即更新显示区域
        """
        pygame.sprite.Sprite.__init__(self)

        self.pos = pos
        if tag:
            self.tag = tag
        else:
            self.tag = str(id(self))
        self.type = 'mypgui.ui_base'
        self.draw_delta = (0, 0)  # 绘制时的偏移量
        self.layer = layer
        self._hide = False
        self._destroyed = False
        self._is_ready = False
        self.str_size = size
        self.size = None
        # self.sons = ui_group.uiGroup()
        self.parent = pygame.display.get_surface() if parent is None else parent
        self.doDisplayUpdate = doDisplayUpdate
        self._do_resize = True
        if do_ready:
            self._ready()
        #self.rect.width, self.rect.height = self.image.get_width(), self.image.get_height()

    def set_draw_delta(self, delta):
        self.draw_delta = delta

    def get_absolute_offset(self):
        """累加所有父级位置，得到组件相对于屏幕的坐标偏移。"""
        x, y = self.draw_delta
        parent = self.parent
        while parent is not None:
            parent_rect = getattr(parent, 'rect', None)
            if parent_rect is not None:
                x += parent_rect.x
                y += parent_rect.y
            parent_delta = getattr(parent, 'draw_delta', (0, 0))
            x += parent_delta[0]
            y += parent_delta[1]
            parent = getattr(parent, 'parent', None)
        return x, y

    def get_absolute_rect(self):
        """返回组件在屏幕坐标系中的矩形。"""
        return self.rect.move(self.get_absolute_offset())

    def _get_layout_surface(self, screen=None):
        if screen is not None:
            if isinstance(screen, pygame.Surface):
                return screen
            raise TypeError('layout screen must be a pygame.Surface')

        parent = self.parent
        while parent is not None:
            if isinstance(parent, pygame.Surface):
                return parent
            parent_image = getattr(parent, 'image', None)
            if isinstance(parent_image, pygame.Surface):
                return parent_image
            parent = getattr(parent, 'parent', None)

        screen = pygame.display.get_surface()
        if isinstance(screen, pygame.Surface):
            return screen
        raise RuntimeError('cannot calculate layout without a display surface')

    def _get_image_size(self):
        if "image"  in self.__dict__ and isinstance(self.image, pygame.Surface):
            return self.image.get_size()
        return 0, 0

    @staticmethod
    def _resolve_layout_value(value, aliases):
        if not isinstance(value, str):
            return value
        tree = _LAYOUT_EXPR_CACHE.get(value)
        if tree is None:
            try:
                tree = ast.parse(value, mode='eval').body
            except SyntaxError as exc:
                raise ValueError(f'无效的布局表达式: {value!r}') from exc
            if len(_LAYOUT_EXPR_CACHE) >= 1024:
                _LAYOUT_EXPR_CACHE.clear()
            _LAYOUT_EXPR_CACHE[value] = tree

        def _eval(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.Name):
                if node.id in aliases:
                    return aliases[node.id]
                raise ValueError(f'不支持的布局表达式: {value!r}')
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                operand = _eval(node.operand)
                return operand if isinstance(node.op, ast.UAdd) else -operand
            if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)):
                left = _eval(node.left)
                right = _eval(node.right)
                if isinstance(node.op, ast.Add):
                    return left + right
                if isinstance(node.op, ast.Sub):
                    return left - right
                if isinstance(node.op, ast.Mult):
                    return left * right
                if isinstance(node.op, ast.Div):
                    return left / right
                if isinstance(node.op, ast.FloorDiv):
                    return left // right
                return left % right
            raise ValueError(f'不支持的布局表达式: {value!r}')

        return _eval(tree)

    def update_position(self, screen=None):
        screen = self._get_layout_surface(screen)
        width, height = screen.get_size()
        self.rect.x = self._resolve_layout_value(
            self.pos[0],
            {'mid': (width - self.rect.width) / 2, 'right': width - self.rect.width, 'left': 0,
             'width': self.rect.width, 'img': self.rect.width}
        )
        self.rect.y = self._resolve_layout_value(
            self.pos[1],
            {'mid': (height - self.rect.height) / 2, 'bottom': height - self.rect.height, 'top': 0,
             'img': self.rect.height, 'height': self.rect.height}
        )
        self._update_real_rect()

    def update_size(self, screen=None):
        if self.str_size is None:
            raise ValueError('size为None时无法计算尺寸，请在自定义组件中重写update_size()函数')
        screen = self._get_layout_surface(screen)
        w, h = screen.get_size()
        image_width, image_height = self._get_image_size()
        self.size = (self._resolve_layout_value(self.str_size[0], {'mid': w / 2, 'width': w, 'img': image_width}),
                      self._resolve_layout_value(self.str_size[1], {'mid': h / 2, 'height': h, 'img': image_height}))

    def set_position(self, pos, screen=None):
        self.pos = pos
        self.update_position(screen)

    def set_size(self, size, screen=None):
        self.str_size = size
        self.update_size(screen)
        self.rect.size = self.size
        self.image = pygame.transform.scale(self.image, self.size)
        self.update_position(screen)

    def _update_real_rect(self):
        self.real_rect = self.get_absolute_rect()

    def set_do_resize(self, v : bool):
        self._do_resize = v

    def display_update(self, screen, rect):
        """子 Surface 只负责合成，只有绘制到根屏幕时才刷新显示。"""
        if self.doDisplayUpdate and screen is pygame.display.get_surface():
            pygame.display.update(rect)

    def draw(self, screen, sub_rect=None):
        if not self._hide:
            if self._do_resize:
                self.do_resize(screen)
            if sub_rect is None:
                draw_rect = screen.blit(self.image, self.rect.move(self.draw_delta))
            else:
                draw_rect = screen.blit(self.image.subsurface(sub_rect), self.rect.move(self.draw_delta))
            self.display_update(screen, draw_rect)

    def do_resize(self, screen):
        if event.has_event(pygame.VIDEORESIZE):
            self._when_window_resize_func(screen)

    def _when_window_resize_func(self, screen):
        self.update_size(screen)
        self.update_position(screen)

    def when_resize(self):

        def decorator(func):
            self._when_window_resize_func = func
            return func

        return decorator

    def update(self, screen, *args, **kwargs):
        pass

    def hide(self):
        self._hide = True

    def show(self):
        if not self._destroyed:
            self._hide = False

    def set_parent(self, parent):
        if self._destroyed:
            raise RuntimeError('cannot set parent for a destroyed component')
        if parent is None:
            parent = pygame.display.get_surface()
        if self.parent is parent:
            if not isinstance(parent, pygame.Surface):
                self.doDisplayUpdate = False
            return
        if _can_ui_remove(self.parent):
            self.parent.remove(self)
        self.parent = parent
        self.doDisplayUpdate = False
        self._ready()

    def _ready(self):
        screen = self._get_layout_surface()
        if self.str_size is None:
            raise ValueError('size为None时无法执行_ready()函数，请在自定义组件中重写_ready()函数')
        self.update_size(screen)
        self.rect = pygame.Rect((0, 0, self.size[0], self.size[1]))
        if 'image' not in self.__dict__:
            self.image = pygame.Surface(self.size, pygame.SRCALPHA).convert_alpha()
        self.update_position(screen)
        self._is_ready = True

    def destroy(self):
        """
        安全地销毁组件及其子组件。
        重复调用不会产生副作用，返回值表示本次是否实际销毁了组件。
        """
        if self._destroyed:
            return False
        self._destroyed = True
        self._hide = True

        # 回调可能在销毁时修改父容器，因此不能直接遍历原列表。
        for child in list(getattr(self, 'son_list', ())):
            child.destroy()
        if hasattr(self, 'son_list'):
            self.son_list.clear()
        if hasattr(self, 'sons'):
            self.sons.clear()

        group = getattr(self, 'group', None)
        if group is not None and hasattr(group, 'remove'):
            group.remove(self)
        parent = self.parent
        if _can_ui_remove(parent):
            parent.remove(self)
        self.parent = None
        if hasattr(self, 'group'):
            self.group = None
        if hasattr(self, 'is_alive'):
            self.is_alive = False
        self.kill()
        return True

    def is_pos_in(self, pos) -> bool:
        # 注意：这里的鼠标检测的是绝对位置，不是相对位置，因此只要写入main函数的mouse就行
        return self.get_absolute_rect().collidepoint(pos)

    def is_mouse_in(self, mouse) -> bool:
        # 注意：这里的鼠标检测的是绝对位置，不是相对位置，因此只要写入main函数的mouse就行
        return self.get_absolute_rect().collidepoint(mouse.rect.topleft)
