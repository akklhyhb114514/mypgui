# 在程序运行时处理图像
# v3.0 2026/12/16
import pygame

_numpy_load = False


def round_corner_surface_ex(surface, r1, r2, r3, r4, fxaa=True):
    """
    注意：可用pygame.draw.rect(surface, color, rect, border_radius=corner_radius)直接绘制!!!!!
    给输入的Surface对象添加四个角独立可控的圆角效果，返回新的带透明圆角的Surface
    :param surface: 待处理的pygame.Surface对象
    :param r1: 左上角圆角半径（像素）
    :param r2: 右上角圆角半径（像素）
    :param r3: 右下角圆角半径（像素）
    :param r4: 左下角圆角半径（像素）
    :param fxaa: 是否开启抗锯齿，True时圆角边缘平滑无锯齿，False时保持原生硬边缘
    :return: 处理完成的异形圆角透明Surface
    """
    w, h = surface.get_size()

    # 第一级约束：同一条边上的两个圆角半径之和不能超过边长
    if r1 + r2 > w or r3 + r4 > w:
        raise ValueError('圆弧半径之和不能超过图片宽度!')
    if r2 + r3 > h or r1 + r4 > h:
        raise ValueError('圆弧半径之和不能超过图片高度!')

    # 超采样尺寸适配抗锯齿
    scale = 2 if fxaa else 1
    sw, sh = w * scale, h * scale
    r1s, r2s, r3s, r4s = r1 * scale, r2 * scale, r3 * scale, r4 * scale

    mask = pygame.Surface((sw, sh), pygame.SRCALPHA)
    mask.fill((255, 255, 255, 255))

    def _cut_corner(radius, pos, center):
        if radius <= 0:
            return
        corner = pygame.Surface((radius, radius), pygame.SRCALPHA)
        # Keep RGB white even in transparent pixels so smoothscale does not darken edges.
        corner.fill((255, 255, 255, 0))
        pygame.draw.circle(corner, (255, 255, 255, 255), center, radius)
        mask.blit(corner, pos, special_flags=pygame.BLEND_RGBA_MULT)

    _cut_corner(r1s, (0, 0), (r1s, r1s))
    _cut_corner(r2s, (sw - r2s, 0), (0, r2s))
    _cut_corner(r3s, (sw - r3s, sh - r3s), (0, 0))
    _cut_corner(r4s, (0, sh - r4s), (r4s, 0))

    if fxaa:
        mask = pygame.transform.smoothscale(mask, (w, h))

    result_surf = surface.copy().convert_alpha()
    result_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return result_surf


def _deeper_surface_fallback(surface, depth):
    """逐像素颜色加深（无 numpy 时使用），保留 alpha 通道。"""
    rect = surface.get_rect()
    for x in range(0, rect.width):
        for y in range(0, rect.height):
            color = surface.get_at((x, y))
            alpha = color[3] if len(color) > 3 else 255
            surface.set_at((x, y), (
                max(min(int(color[0] * depth), 255), 0),
                max(min(int(color[1] * depth), 255), 0),
                max(min(int(color[2] * depth), 255), 0),
                alpha,
            ))
    return surface


try:
    from numpy import clip

    _numpy_load = True

    def deeper_surface(surface, depth):
        """
        高性能版本的颜色加深函数(会改变原surface！)
        """
        try:
            pixels = pygame.surfarray.pixels3d(surface)
        except ValueError:
            return _deeper_surface_fallback(surface, depth)
        pixels[:, :, :] = clip(pixels * depth, 0, 255)
        del pixels
        return surface

except ImportError:
    def deeper_surface(surface, depth):
        """旧版逐像素方法（仅保留用于兼容）"""
        return _deeper_surface_fallback(surface, depth)


def translate_color(surface, old_color, new_color, float_value=0):
    # 返回原图像
    rect = surface.get_rect()
    float_value1 = 1 + float_value
    float_value2 = 1 - float_value
    float_color1 = (old_color[0] * float_value1, old_color[1] * float_value1, old_color[2] * float_value1)
    float_color2 = (old_color[0] * float_value2, old_color[1] * float_value2, old_color[2] * float_value2)
    for x in range(0, rect.width):
        for y in range(0, rect.height):
            color = surface.get_at((x, y))
            if float_color1[0] >= color[0] >= float_color2[0] and float_color1[1] >= color[1] >= float_color2[1] and \
                    float_color1[2] >= color[2] >= float_color2[2]:
                color = (new_color[0],
                         new_color[1],
                         new_color[2],
                         color[3])
                surface.set_at((x, y), color)
    return surface


def cleaner_color(surface, need_color, color_key, float_value=0.3):
    # 返回原图像
    need_color1 = (need_color[0] * (1 - float_value) // 1, need_color[1] * (1 - float_value) // 1,
                   need_color[2] * (1 - float_value) // 1)
    need_color2 = (need_color[0] * (1 + float_value) // 1, need_color[1] * (1 + float_value) // 1,
                   need_color[2] * (1 + float_value) // 1)
    rect = surface.get_rect()
    for x in range(0, rect.width):
        for y in range(0, rect.height):
            color = surface.get_at((x, y))
            if (need_color1[0] <= color[0] <= need_color2[0] and need_color1[1] <= color[1] <= need_color2[1] and
                    need_color1[2] <= color[2] <= need_color2[2]):
                surface.set_at((x, y), (need_color[0], need_color[1], need_color[2], color[3]))
    surface.set_colorkey(color_key)
    return surface


def scaled_surface(surface, scale):
    rect = surface.get_rect()
    w = int(round(rect.w * scale))
    h = int(round(rect.h * scale))
    return pygame.transform.scale(surface, (w, h))


def scale_surface_border(surface, size, border=1):
    """Scale a surface while preserving the outer border pixels.
    返回新surface对象"""
    src_w, src_h = surface.get_size()
    dst_w, dst_h = size
    border = int(border)
    if border <= 0 or src_w < 2 * border or src_h < 2 * border or dst_w < 2 * border or dst_h < 2 * border:
        return pygame.transform.scale(surface, size)

    left = top = right = bottom = border
    center_src_w = src_w - left - right
    center_src_h = src_h - top - bottom
    center_dst_w = dst_w - left - right
    center_dst_h = dst_h - top - bottom

    result = pygame.Surface((dst_w, dst_h), pygame.SRCALPHA).convert_alpha()

    result.blit(surface, (0, 0), (0, 0, left, top))
    result.blit(surface, (dst_w - right, 0), (src_w - right, 0, right, top))
    result.blit(surface, (0, dst_h - bottom), (0, src_h - bottom, left, bottom))
    result.blit(surface, (dst_w - right, dst_h - bottom), (src_w - right, src_h - bottom, right, bottom))

    if center_dst_w > 0 and center_src_w > 0:
        top_edge = pygame.transform.scale(surface.subsurface((left, 0, center_src_w, top)), (center_dst_w, top))
        bottom_edge = pygame.transform.scale(surface.subsurface((left, src_h - bottom, center_src_w, bottom)),
                                             (center_dst_w, bottom))
        result.blit(top_edge, (left, 0))
        result.blit(bottom_edge, (left, dst_h - bottom))

    if center_dst_h > 0 and center_src_h > 0:
        left_edge = pygame.transform.scale(surface.subsurface((0, top, left, center_src_h)), (left, center_dst_h))
        right_edge = pygame.transform.scale(surface.subsurface((src_w - right, top, right, center_src_h)),
                                            (right, center_dst_h))
        result.blit(left_edge, (0, top))
        result.blit(right_edge, (dst_w - right, top))

    if center_dst_w > 0 and center_dst_h > 0 and center_src_w > 0 and center_src_h > 0:
        center = pygame.transform.scale(surface.subsurface((left, top, center_src_w, center_src_h)),
                                        (center_dst_w, center_dst_h))
        result.blit(center, (left, top))

    return result


def round_corner_surface(surface, r, fxaa=True):
    # 单参数版本直接复用四参数逻辑
    return round_corner_surface_ex(surface, r, r, r, r, fxaa)


if __name__ == '__main__':
    def test_round_corner_surface():
        from mypgui import debug_tool, colors
        pygame.init()
        s = pygame.display.set_mode((640, 480), pygame.SRCALPHA)
        test_surface = pygame.Surface((720, 720))
        test_surface.fill(colors.windows_button_bg)
        r = debug_tool.timer(round_corner_surface_ex, 10, test_surface.copy(), 10, 10, 10, 10, 1)
        debug_tool.view_image(r[0], '', colors.black)


    test_round_corner_surface()
