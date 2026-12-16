# 所有ui group组件的基类
# 提供组件管理方法
class uiGroup:

    def __init__(self, zoom=0, tag=''):
        """
        :param zoom: 组在屏幕上的绘制顺序
        :param tag: 组的字符串标识
        """
        self.sons = {}
        self.son_list = []
        if tag:
            self.tag = tag
        else:
            self.tag = str(id(self))
        self.type = 'mypgui.ui_group'
        self.zoom = zoom

    def add(self, *sons):
        """
        添加子元素
        :param son:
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

    def find(self, name):
        if name not in self.sons.keys():
            raise Exception(f'{name} not found')
        return self.sons[name]

    def delete(self, name):
        if name not in self.sons:
            raise Exception(f'{name} not found')
        return self.sons[name].destroy()

    def remove(self, son):
        """从组中解绑组件，但不销毁组件。"""
        tag = son if isinstance(son, str) else getattr(son, 'tag', None)
        current = self.sons.pop(tag, None)
        if current is None:
            return None
        if current in self.son_list:
            self.son_list.remove(current)
        if getattr(current, 'group', None) is self:
            current.group = None
        return current

    def destroy_all(self):
        for son in list(self.son_list):
            son.destroy()

    def update(self, screen, mouse=None, *args, **kwargs):
        for son in list(self.son_list):
            son.update(screen, mouse)

    def draw(self, screen):
        for son in list(self.son_list):
            son.draw(screen)
