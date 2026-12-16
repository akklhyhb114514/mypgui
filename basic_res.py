import pygame
import mypgui.colors

window11_button_bg = pygame.surface.Surface((16, 8))
window11_button_bg.fill(mypgui.colors.windows_button_bg)
pygame.draw.rect(window11_button_bg, mypgui.colors.windows_button_wl, window11_button_bg.get_rect(), 1)

