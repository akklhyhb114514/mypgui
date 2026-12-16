# 生成pygame文字图片
import pygame

from mypgui import font as ft
from mypgui import string_solver

line_distant = 5  # 行间距
# 字体缓存
all_fonts = {}


def is_chinese_char(c: str) -> bool:
    # 校验单个字符是否为中文
    return len(c) == 1 and '\u4e00' <= c <= '\u9fff'


def is_english_char(c: str) -> bool:
    # 校验单个字符是否为半角英文字母
    return len(c) == 1 and ('a' <= c <= 'z' or 'A' <= c <= 'Z')


def clear_font_cache():
    all_fonts.clear()


def get_font(font_name):  # font_name: 字体大小_(粗+斜*2)
    if font_name not in all_fonts:
        font_size, model = map(int, font_name.split('_'))
        font_ = pygame.font.Font(ft.default_font_path, font_size)
        if model == 1:
            font_.set_bold(True)
        elif model == 2:
            font_.set_italic(True)
        elif model == 3:
            font_.set_bold(True)
            font_.set_italic(True)
        all_fonts[font_name] = font_
    return all_fonts[font_name]


def get_char_positions(string: str) -> list:
    """返回字符串中每个字符边界的 x 坐标（左边界为 0）。"""
    positions = [0]
    offset = 0
    for text, _color, size, bold, italic, _special in string_solver.split_string(string):
        font = get_font(f'{size}_{bold + italic * 2}')
        for end in range(1, len(text) + 1):
            positions.append(offset + font.size(text[:end])[0])
        offset += font.size(text)[0] if text else 0
    return positions


# 用于创建单行文字图片
def create_line(string: str, bg=None, string_y=0, split=0) -> list:
    if bg is None:
        bg = ft.default_bg_color
    # 使用 split_string 函数将字符串拆分为字符列表
    anyed_str = string_solver.split_string(string)
    # 创建一个空列表，用于存储加载的图片
    loaded_images = []
    # 创建一个空列表，用于存储符号的位置信息
    symbol_place = []
    # 创建一个变量，用于存储总的宽度
    total_height = 0
    # 创建一个列表，用于存储每个字符的图片位置（x坐标）
    image_place_x = [0] * (len(anyed_str) + 1)
    # 创建一个变量，用于记录当前字符的索引
    j = 0
    for i in anyed_str:
        font = get_font(f'{i[2]}_{i[3] + i[4] * 2}')
        font_image = font.render(i[0], ft.font_faxx, i[1])
        # 获取渲染后的字体图像的大小
        font_rect = font_image.get_rect()
        # 记录当前图像位置
        image_place_x[j + 1] = image_place_x[j] + font_rect.width  # 这里当i=0时访问列表最后一个值也为0
        # 如果当前字符是特殊字符，则将其位置信息添加到符号位置列表中
        if i[5] != ft.default_font_special:
            symbol_place.append(
                [(image_place_x[j], string_y, image_place_x[j] + font_rect.width, string_y + font_rect.height),
                 i[0], i[5]])  # 表示一个长方形，第二个表示内容，最后一个表示模式
        total_height = max(total_height, font_rect.height)
        # 将渲染后的字体图像添加到已加载的图片列表中
        loaded_images.append(font_image)
        # 增加当前字符索引
        j += 1
    if not anyed_str:
        total_height = get_font(f'{ft.default_font_size}_0').get_linesize()
    # 创建一个与总宽度和总高度相同的 pygame.Surface 对象
    total_height = max(1, total_height) + line_distant
    line_image = pygame.Surface((max(0, image_place_x[-1]), total_height), pygame.SRCALPHA).convert_alpha()
    line_image.fill(bg)
    # 遍历已加载的图片列表，将每个图片blit到画布上
    for i in range(len(loaded_images)):
        line_image.blit(loaded_images[i],
                        (image_place_x[i], total_height - loaded_images[i].get_height() - line_distant // 2))
    # 返回一行文本图像和其符号位置信息
    return [line_image, symbol_place]


# 用于创建整段文字图片
def create_paragraph(string: str, bg=None) -> list:
    if bg is None:
        bg = ft.default_bg_color
    lines = string.split('\n')
    line_images = []  # 缓存单行图片
    symbol_place = []  # 特殊值位置
    line_place_y = [0] * (len(lines) + 1)  # 每行图片位置
    total_width = 0  # 总宽度
    for i in range(len(lines)):
        line_image, symbol_place_temp = create_line(lines[i], bg, line_place_y[i])[:2]
        line_width = line_image.get_width()
        symbol_place += symbol_place_temp
        line_images.append(line_image)
        total_width = max(total_width, line_width)
        line_place_y[i + 1] = line_place_y[i] + line_image.get_height()
    line_image = pygame.Surface((total_width, line_place_y[-1]), pygame.SRCALPHA).convert_alpha()
    line_image.fill(bg)
    for i in range(len(line_images)):
        line_image.blit(line_images[i], (0, line_place_y[i]))
    return [line_image, symbol_place]


# for test
def show_image(image):
    screen = pygame.display.set_mode((image.get_width(), image.get_height()))
    screen.blit(image, (0, 0))
    pygame.display.flip()
    while 1:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return


def test_create_line(string: str):
    pygame.init()
    screen = pygame.display.set_mode((32, 32))
    line_image, symbol_place = create_line(string)
    print('symbol_place:', symbol_place)
    show_image(line_image)


def test_create_paragraph(string: str):
    pygame.init()
    screen = pygame.display.set_mode((32, 32))
    paragraph_image, symbol_place = create_paragraph(string)
    show_image(paragraph_image)

# test_create_line('asdefe')
