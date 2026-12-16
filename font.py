import pygame

default_font_path = None
default_bg_color = (0, 0, 0, 0)
default_fg_color = (0, 0, 0)
default_font_size = 20
default_font_bold = 0
default_font_italic = 0
default_font_special = '0'  # '0':普通字符, '1':普通按钮, '2':显示信息栏

font_faxx = True


def _match_font(name: str):
    try:
        return pygame.font.match_font(name)
    except Exception:
        return None


def _clear_font_cache():
    try:
        from mypgui import string_image
        string_image.clear_font_cache()
    except Exception:
        pass


default_font_path = _match_font('fangsong')


def set_default_font(name: str) -> None:
    global default_font_path
    default_font_path = _match_font(name)
    _clear_font_cache()


def set_default_font_path(path: str) -> None:
    '''
    :param path: pygame.font.match_font('...')
    :return:
    '''
    global default_font_path
    default_font_path = path
    _clear_font_cache()


def set_default_bg_color(color: tuple) -> None:
    global default_bg_color
    default_bg_color = color


def set_font_faxx(faxx: bool):
    global font_faxx
    font_faxx = faxx
