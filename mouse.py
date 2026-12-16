# 鼠标指针
import warnings

import pygame

'''
            .......
  .////. .//      //. .////.
//     //   .    .  //    //
//        ---------       //
//     //           //    //
 .////. .////   ///. .////.
           //  //
            .//.
        恭喜你发现了老鼠!
'''

textmarker_picture = (
    "ooo ooo ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "   o    ",
    "ooo ooo ",
)

thickarrow_picture = (
    "XX                      ",
    "X.X                     ",
    "X..X                    ",
    "X...X                   ",
    "X....X                  ",
    "X.....X                 ",
    "X......X                ",
    "X.......X               ",
    "X........X              ",
    "X.........X             ",
    "X..........X            ",
    "X...........X           ",
    "X............X          ",
    "X........XXXXXX         ",
    "X...XX...X              ",
    "X..X XX...X             ",
    "X.X  XX...X             ",
    "XX    XX...X            ",
    "      XX...X            ",
    "       XX...X           ",
    "        XXXX            ",
    "                        ",
    "                        ",
    "                        ",
)

textmarker_strings = [(8, 16), (1, 1)]
thickarrow_strings = [(24, 24), (1, 1)]
_cursor_inited = False
cursors = {'textmarker': textmarker_strings,
           'thickarrow': thickarrow_strings}


def init_cursor() -> None:
    global textmarker_strings
    global thickarrow_strings
    global _cursor_inited

    if not _cursor_inited:
        thickarrow_strings += list(pygame.cursors.compile(thickarrow_picture))
        textmarker_strings += list(pygame.cursors.compile(textmarker_picture))
        _cursor_inited = True


class Mouse(pygame.sprite.Sprite):

    def __init__(self, image=None):
        """
        :param image: 可选的鼠标指针图片
        """
        pygame.sprite.Sprite.__init__(self)
        if image is None:
            self.image = None
            self.rect = pygame.Rect((0, 0, 1, 1))
        else:
            self.image = image
            self.rect = self.image.get_rect()
        self.rect.x = - 1023
        self.rect.y = - 1023

    def set_cursor(self, name: str):
        '''
        :param name: 'textmarker'/'thickarrow'
        '''
        if not _cursor_inited:
            warnings.warn('更改失败,请先初始化cursor!', RuntimeWarning)
            return
        try:
            pygame.mouse.set_cursor(*cursors[name])
        except (KeyError, pygame.error) as exc:
            warnings.warn(f'设置光标失败: {exc}', RuntimeWarning)

    def update(self, screen=None):
        self.rect.x, self.rect.y = pygame.mouse.get_pos()
        if self.image and screen:
            screen.blit(self.image, self.rect)

    def update_pos(self, pos):
        self.rect.x = pos[0]
        self.rect.y = pos[1]

    def delta_mouse(self, mouse1 , mouse2 : tuple | list):
        self.rect.x = mouse1.rect.x - mouse2[0]
        self.rect.y = mouse1.rect.y - mouse2[1]

    def __add__(self, other):
        result = Mouse(self.image)
        if isinstance(other, Mouse):
            result.rect.x = self.rect.x + other.rect.x
            result.rect.y = self.rect.y + other.rect.y
            return result
        elif isinstance(other, tuple | list):
            result.rect.x = self.rect.x + other[0]
            result.rect.y = self.rect.y + other[1]
            return result
        raise TypeError("can only add Mouse or tuple or list!")

    def __sub__(self, other):
        result = Mouse(self.image)
        if isinstance(other, Mouse):
            result.rect.x = self.rect.x - other.rect.x
            result.rect.y = self.rect.y - other.rect.y
            return result
        elif isinstance(other, tuple | list):
            result.rect.x = self.rect.x - other[0]
            result.rect.y = self.rect.y - other[1]
            return result
        raise TypeError("can only sub Mouse or tuple or list!")
