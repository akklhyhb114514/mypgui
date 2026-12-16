from wcwidth import wcswidth

from mypgui import colors

NORMAL_CHARS = list('0123456789abcdefghijklmnopqrstuvwxyz')  # 0-9 a-z


def align(text, width, fill=' ') -> str:
    text = str(text)
    text_width = wcswidth(text)
    if text_width < 0:
        text_width = len(text)
    padding = max(0, width - text_width)
    return f"{text}{fill * padding}"


def print_highlight(text, highlight_words, color='yellow') -> str:
    """
    高亮文本中的指定词汇
    :param text: 原始文本
    :param highlight_words: 需要高亮的词汇列表
    :param color: 颜色名称（red/green/yellow/blue/bold）
    """
    for word in highlight_words:
        text = text.replace(word, f"{colors.ANSI_COLORS[color]}{word}{colors.ANSI_COLORS['reset']}")
    return text


def highlight(text, color) -> str:
    return f"{colors.ANSI_COLORS[color]}{text}{colors.ANSI_COLORS['reset']}"


def get_title(title_str, color=None, title_unit='─', window_width=80) -> str:
    # 总长度64字符（参考线长度）
    title_width = wcswidth(title_str)
    if title_width < 0:
        title_width = len(title_str)
    total_space = max(0, window_width - title_width - 2)  # 减去标题和两个空格
    left = total_space // 2
    right = total_space - left
    if color:
        title_str = f"{colors.ANSI_COLORS[color]}{title_str}{colors.ANSI_COLORS['reset']}"
    # 使用format确保精确填充
    return "{0}{1}{2}".format(
        title_unit * left,
        f' {title_str} ',
        title_unit * right
    )


def print_center(text, length, fill=' ') -> str:
    text = str(text)
    text_width = wcswidth(text)
    if text_width < 0:
        text_width = len(text)
    left_padding = (length - text_width) // 2
    right_padding = length - text_width - left_padding
    # 处理边界情况（当总长度小于文本宽度时）
    left_padding = max(0, left_padding)
    right_padding = max(0, right_padding)
    return fill * left_padding + text + fill * right_padding
