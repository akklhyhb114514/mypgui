# 基础库，用于坐标变换

def get_real_pos(pos, screen, rect):
    x, y = pos[0], pos[1]
    if type(x) is str:
        if 'mid' in x:
            x = x.replace('mid', str(screen.get_width() // 2 - rect.width // 2))
        elif 'right' in x:
            x = x.replace('right', str(screen.get_width() - rect.width))
        elif 'left' in x:
            x = x.replace('left', '0')
    if type(y) is str:
        if 'mid' in y:
            y = y.replace('mid', str(screen.get_height() // 2 - rect.height // 2))
        elif 'bottom' in y:
            y = y.replace('bottom', str(screen.get_height() - rect.height))
        elif 'top' in y:
            y = y.replace('top', '0')
    return eval(x), eval(y)
