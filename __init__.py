# @name : mypgui
# 基于pygame的最好最全的ui包
# 将之前的碎片文件进行了整合并添加大量常用模块
# v1.0 for 函数编辑器3  2026/12/16
#-------------------------------此处分割线---------------------------
# 先帝祖训：
#   千万不要用ai优化这个库了
#   在GPT的努力下，这个库成功被优化为了屎山
#   现在稍微改一个地方就可能出现崩溃
#   需要先人古法编程程序员的保佑！
#   （虽然我估计GTP就是先人的屎山代码训练多了就写出来都是屎山了）
# 
#                        _ooOoo_
#                       o8888888o
#                       88" . "88
#                       (| -_- |)
#                       O\  =  /O
#                    ____/`---'\____
#                  .'  \\|     |//  `.
#                 /  \\|||  :  |||//  \
#                /  _||||| -:- |||||_  \
#                |   | \\\  -  /'| |   |
#                | \_|  `\`---'//  |_/ |
#                \  .-\__ `-. -'__/-.  /
#              ___`. .'  /--.--\  `. .'___
#           ."" '<  `.___\_<|>_/___.' _> \"".
#          | | :  `- \`. ;`. _/; .'/ /  .' ; |
#          \  \ `-.   \_\_`. _.'_/_/  -' _.' /
#===========`-.`___`-.__\ \___  /__.-'_.'_.-'================
#                        `=--=-'                    
#                 先人保佑       永无BUG
#                        #     #     #
#                       #     #     #
#                      #     #     #
#                       \    |    / 
#                        \   |   /
#                         \  |  /
#                          \ | /
#                           \|/
#                       （烧香保佑）
#



import importlib.util
import warnings


def check_module_exists(module_name: str) -> bool:
    # 仅查找模块元信息，不执行导入、不运行模块代码
    return importlib.util.find_spec(module_name) is not None


if check_module_exists("pygame"):
    import pygame

    pygame.init()
else:
    raise Exception('Please install pygame first')
if not check_module_exists("numpy"):
    warnings.warn('未检测到numpy库!只能使用低速图片处理方法，若要使用高速方法，请先安装numpy库!', RuntimeWarning)

if not check_module_exists("PIL"):
    warnings.warn('未检测到pillow库!只能使用低速图片处理方法，若要使用高速方法，请先安装pillow库!', RuntimeWarning)

from . import blood_bar
from . import button
from . import colors
from . import debug_tool
from . import event
from . import font
from . import fps
from . import frame
from . import image
from . import label
from . import menu
from . import mouse
from . import paragraph
from . import scroll_button
from . import signal
from . import string_solver
from . import string_image
from . import surface
from . import ui_base
from . import ui_group
from . import windows
from . import text
from . import container
from . import resource_manager
from . import layer
from . import entry

def init_basic_res():
    from . import basic_res

try:
    import wcwidth
    from . import better_print
except ImportError:
    warnings.warn(
        "Warning: wcwidth module not found. Some features may not work properly. Please install wcwidth for full functionality.",
        RuntimeWarning)
