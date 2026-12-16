import ast

from mypgui import colors
from mypgui import font

# constant
color_split = ' $fmc '  # 设置分隔符
string_split = ' $str '  # 字符串分隔符
cofing_split = ' $~ '  # 参数分隔符
space_occupy = '&'  # 空格占位符(最后被移除，方便编程时编辑)


# 格式(颜色, 字体大小, 加粗, 斜体, 特殊标志, 字符串)
# 示例： 'abc $fmc (255,0,0) $~ 32 $~ 1 $~ 0 $~ 0 $str def'
#        ^                                  ^
#        黑                                红、加粗
# 结果：[('abc', (0, 0, 0), 20, 0, 0, 0), ('def', (255, 0, 0), 32, 1, 0, 0)]


def default_value(l, index, default):
    if len(l) <= index:
        return default
    return l[index]


def insert_string(text, word, x, y, split='\n'):
    '''
    Example:
    --------
    >>> insert_string("abc\nb", 'd', 1, 0)
    'adbc\nb'
    :param word:
    :param x:
    :param y:
    :param split:
    :return:
    '''
    l = text.split(split)
    l[y] = l[y][:x] + word + l[y][x:]
    return split.join(l)


def delete_string(text, x, y, length=1, split='\n'):
    '''
    Example:
    --------
    >>> delete_string('abc\nb', 1, 0, 1)
    'ac\nb'
    :param text:
    :param x:
    :param y:
    :param length:
    :param split:
    :return:
    '''
    l = text.split(split)
    l[y] = l[y][:x] + l[y][x + length:]
    return split.join(l)


def replace_string(text, word, x, y, length=1, split='\n'):
    '''
    Example:
    --------
    >>> replace_string('abc\nb', 'd', 1, 0, 1)
    'adc\nb'
    :param text:
    :param word:
    :param x:
    :param y:
    :param length:
    :param split:
    :return:
    '''
    l = text.split(split)
    l[y] = l[y][:x] + word + l[y][x + length:]
    return split.join(l)


def rect_collide(x1, y1, x2, y2, pos):
    return x1 <= pos[0] <= x2 and y1 <= pos[1] <= y2


def check_repeat(list1):
    l0 = []
    for i in list1:
        if i not in l0:
            l0.append(i)
        else:
            return True
    return False


def unrepeated_list(list1):
    l0 = []
    for i in list1:
        if i not in l0:
            l0.append(i)
    return l0


def repeating(list1):
    l0 = []
    l1 = []
    for i in list1:
        if i in l0:
            l1.append(i)
        else:
            l0.append(i)
    return l1


# 这是一个名为 split_string 的函数，它接受一个字符串（string）作为输入，并将其分隔为一个列表（list）。
def split_string(string: str) -> list:
    # 创建一个空列表，用于存储分隔后的字符串和颜色
    ayed_l = []
    # 使用字符串分隔符将字符串分隔为列表
    string = string.replace(space_occupy, '')
    l = string.split(color_split)
    l = [item for item in l if item != '']
    # 遍历列表中的每个字符串
    for s in l:
        # 使用字符串分隔符将每个字符串分隔为元组
        t = s.split(string_split)
        # 如果列表长度为 1，则将字符串添加到列表中，并使用默认颜色（默认颜色为黑色）
        if len(t) == 1:
            ayed_l.append((t[0], font.default_fg_color, font.default_font_size, 0, 0, 0))
        # 如果列表长度为 2，则将字符串和颜色添加到列表中
        else:
            # 使用字符串分隔符将颜色分隔为列表
            cof = t[0].split(cofing_split)
            color_text = default_value(cof, 0, '').strip()
            if color_text:
                try:
                    color_value = ast.literal_eval(color_text)
                except (ValueError, SyntaxError) as exc:
                    raise ValueError(f'无效的颜色配置: {color_text!r}') from exc
            else:
                color_value = font.default_fg_color
            # 将字符串和颜色添加到列表中
            ayed_l.append(
                (t[1],
                 color_value,
                 int(default_value(cof, 1, font.default_font_size)),
                 int(default_value(cof, 2, font.default_font_bold)),
                 int(default_value(cof, 3, font.default_font_italic)),
                 default_value(cof, 4, font.default_font_special)
                 )
            )
    # 返回列表
    return ayed_l


def create_color_string(string: str, color=colors.black, font_size=font.default_font_size, bold=0, italic=0,
                        special=0) -> str:
    return f' $fmc {color} $~ {font_size} $~ {bold} $~ {italic} $~ {special} $str {string} $fmc '
