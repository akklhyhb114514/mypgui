"""Manual interactive test window for mypgui components.

Run from project root:
    python mypgui/tests/manual_test_window.py

Add ``--smoke`` to run a few frames headless without user interaction:
    python mypgui/tests/manual_test_window.py --smoke
"""

import math
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if '--smoke' in sys.argv and not os.environ.get('SDL_VIDEODRIVER'):
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame

import mypgui
from mypgui import (
    basic_res,
    blood_bar,
    button,
    cartoon,
    colors,
    container,
    entry,
    event,
    font,
    fps,
    frame,
    gif as gif_module,
    image,
    label,
    layer,
    menu,
    mouse,
    paragraph,
    scroll_button,
    select_button,
    signal,
    string_solver,
    surface,
    text,
    windows,
)

WIDTH, HEIGHT = 1280, 800


def set_text_if_changed(component, value):
    if component.text != value:
        component.set_text(value)


def make_panel_title(labels_group, text, pos, tag=''):
    return label.Label(labels_group, text, pos, align='left', tag=tag)


def draw_panels(screen, panels):
    for rect in panels:
        pygame.draw.rect(screen, (248, 249, 250), rect)
        pygame.draw.rect(screen, (190, 196, 206), rect, 1)


def make_grid_surface(width, height):
    surface_ = pygame.Surface((width, height), pygame.SRCALPHA)
    surface_.fill((236, 243, 250, 255))
    for x in range(0, width, 16):
        pygame.draw.line(surface_, (205, 220, 235), (x, 0), (x, height))
    for y in range(0, height, 16):
        pygame.draw.line(surface_, (205, 220, 235), (0, y), (width, y))
    pygame.draw.circle(surface_, colors.orange, (width // 2, height // 2), min(width, height) // 3)
    pygame.draw.rect(surface_, colors.dark_blue, (4, 4, 20, 12), 2)
    return surface_


def make_gif_sheet():
    frame_w, frame_h, frame_count = 40, 40, 6
    sheet = pygame.Surface((frame_w * frame_count, frame_h), pygame.SRCALPHA)
    sheet.fill((0, 0, 0, 0))
    for i in range(frame_count):
        x = i * frame_w
        color = (255, 80 + i * 25, 40 + i * 20)
        pygame.draw.rect(sheet, (235, 240, 250), (x, 0, frame_w, frame_h), 1)
        pygame.draw.circle(sheet, color, (x + 20 + int(10 * math.cos(i / frame_count * math.tau)),
                                          20 + int(10 * math.sin(i / frame_count * math.tau))), 9)
        pygame.draw.rect(sheet, colors.gray, (x + 3, 33, 34, 4))
        pygame.draw.rect(sheet, colors.dark_blue, (x + 3, 33, max(1, int(34 * (i + 1) / frame_count)), 4))
    return sheet, (frame_w, frame_h)


def run_manual_test(smoke=False):
    font.set_default_font('Microsoft YaHei')
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption('mypgui manual component test - ESC to quit')
    canvas = pygame.Surface(screen.get_size()).convert()
    mouse_ = mouse.Mouse()
    fps_ = fps.Fps(('right', 'top'), 60, show=True)

    signal_box = signal.Signal()
    signal_box.set_signal('ready')

    labels_group = label.labelGroup(tag='top_labels')
    paragraphs_group = paragraph.paragraphGroup(tag='top_paragraphs')
    panels = []

    def add_panel(rect, title):
        rect = pygame.Rect(rect)
        panels.append(rect)
        make_panel_title(labels_group, title, (rect.x + 8, rect.y + 5), tag=f'panel_{len(panels)}')
        return rect

    # ---------------------------------------------------------------- header
    make_panel_title(labels_group, 'mypgui manual component test', (20, 8), tag='header_title')
    make_panel_title(labels_group, 'Click / drag / type / scroll. ESC or window close to quit.',
                     (20, 28), tag='header_hint')
    header_signal_label = make_panel_title(labels_group, 'Signal: ready', (300, 8), tag='header_signal')

    help_paragraph = paragraph.Paragraph(
        paragraphs_group,
        'ParagraphGroup:\n  multi-line text with formatting',
        (520, 4),
        align='left',
        tag='help_paragraph',
    )

    # ------------------------------------------------------ Frame panel demo
    demo_frame = frame.Frame((20, 55), (400, 245), bg_color=(225, 234, 244), tag='demo_frame')
    frame_title = label.Label(None, 'Frame + Button + Label + Paragraph', (10, 5),
                              align='left', parent=demo_frame, tag='frame_title')
    demo_frame.add(frame_title)

    click_count = [0]
    hover_count = [0]
    click_label = label.Label(None, 'Clicks: 0', (10, 145), align='left', parent=demo_frame,
                              tag='click_label')
    hover_label = label.Label(None, 'Hover enter: 0', (10, 168), align='left', parent=demo_frame,
                              tag='hover_label')
    state_label = label.Label(None, 'Target: enabled', (200, 142), align='left', parent=demo_frame,
                              tag='target_state')

    def on_click():
        click_count[0] += 1
        set_text_if_changed(click_label, f'Clicks: {click_count[0]}')
        signal_box.set_signal(f'clicked x{click_count[0]}')

    click_button = button.Button(None, (10, 32), (180, 30), text='Click me', parent=demo_frame,
                                 tag='click_button')
    click_button.command()(on_click)

    target_button = button.Button(None, (10, 68), (180, 30), text='Target button', parent=demo_frame,
                                  tag='target_button')
    toggle_button = button.Button(None, (200, 32), (180, 30), text='Disable / enable target',
                                  parent=demo_frame, tag='toggle_button')

    @toggle_button.command()
    def toggle_target():
        if target_button._enable:
            target_button.disable()
            set_text_if_changed(state_label, 'Target: disabled')
        else:
            target_button.enable()
            set_text_if_changed(state_label, 'Target: enabled')

    image_button = button.Button(None, (200, 68), (180, 30), text='Image button',
                                 image=basic_res.window11_button_bg, parent=demo_frame,
                                 tag='image_button')
    image_button.command()(on_click)

    hover_button = button.Button(None, (10, 104), (180, 30), text='Hover me', parent=demo_frame,
                                 tag='hover_button')

    @hover_button.when_mouse_enter()
    def on_hover():
        hover_count[0] += 1
        set_text_if_changed(hover_label, f'Hover enter: {hover_count[0]}')

    demo_group = button.buttonGroup(tag='demo_button_group')
    group_button_a = button.Button(demo_group, (200, 104), (85, 30), text='Group A',
                                   parent=demo_frame, tag='group_button_a')
    group_button_b = button.Button(demo_group, (288, 104), (85, 30), text='Group B',
                                   parent=demo_frame, tag='group_button_b')
    group_button_a.command()(on_click)
    group_button_b.command()(on_click)

    demo_paragraph = paragraph.Paragraph(
        None,
        string_solver.create_color_string('Paragraph with color and bold', colors.blue, 16, 1)
        + '\n'
        + string_solver.create_color_string('second line', colors.black, 14, 0),
        (10, 190),
        align='left',
        parent=demo_frame,
        tag='demo_paragraph',
    )
    for child in (click_button, target_button, toggle_button, image_button, hover_button,
                  click_label, hover_label, state_label, demo_paragraph):
        demo_frame.add(child)

    # --------------------------------------------------------- Entry panel
    entry_rect = add_panel((20, 310, 400, 170), 'Entry / EntryWithLabel')
    name_entry = entry.EntryWithLabel((32, 338), (170, 30), 'Name:', 10,
                                      entry_dict={'tag': 'name_entry'},
                                      label_dict={'tag': 'name_entry_label'})
    password_entry = entry.EntryWithLabel((32, 376), (170, 30), 'Pass:', 10,
                                          show_string='*',
                                          entry_dict={'tag': 'password_entry'},
                                          label_dict={'tag': 'password_entry_label'})
    readonly_entry = entry.EntryWithLabel((32, 414), (170, 30), 'Readonly:', 10,
                                          changeable=False,
                                          entry_dict={'tag': 'readonly_entry'},
                                          label_dict={'tag': 'readonly_entry_label'})
    readonly_entry.entry.set_text('cannot edit')
    entry_status = label.Label(labels_group, 'Entry: click Name and type', (32, 450), align='left',
                               tag='entry_status')

    def update_entry_status():
        set_text_if_changed(
            entry_status,
            f'Entry: {name_entry.entry.get_text()!r}  Pass: {len(password_entry.entry.get_text())} chars',
        )

    @name_entry.entry.when_text_entry()
    def on_name_entry():
        update_entry_status()

    @password_entry.entry.when_text_entry()
    def on_password_entry():
        update_entry_status()

    # --------------------------------------------------------- Select panel
    add_panel((20, 490, 400, 150), 'selectRect / selectButton / selectGroup')
    select_rect = select_button.selectRect((35, 525), width=24, tag='demo_select_rect')
    select_btn = select_button.selectButton((75, 525), 24, 'Option', tag='demo_select_button')
    select_group = select_button.selectGroup((35, 565), ['One', 'Two', 'Three'], 24, towards='x',
                                             max_selected=2, tag='demo_select_group')
    select_status = label.Label(labels_group, 'Select: -', (35, 605), align='left', tag='select_status')

    # ------------------------------------------------------ Container panel
    add_panel((20, 650, 400, 135), 'Container')
    circle_thumb_container = pygame.Surface((16, 16), pygame.SRCALPHA)
    circle_thumb_container.fill((0, 0, 0, 0))
    pygame.draw.circle(circle_thumb_container, colors.green, (8, 8), 8)
    pygame.draw.circle(circle_thumb_container, colors.white, (8, 8), 8, 1)
    container_obj = container.Container((35, 684), (370, 88), (740, 300), bg_color=colors.white,
                                        scroll_pos=(('right', 0), (0, 'bottom - 6')),
                                        scroll_image=(None, circle_thumb_container))
    container_obj.total_image.fill(colors.white)
    for gx in range(0, 740, 40):
        pygame.draw.line(container_obj.total_image, (225, 228, 236), (gx, 0), (gx, 300))
    for gy in range(0, 300, 40):
        pygame.draw.line(container_obj.total_image, (225, 228, 236), (0, gy), (740, gy))
    for i in range(10):
        block_color = (80 + i * 15, 140, 220 - i * 12)
        pygame.draw.rect(container_obj.total_image, block_color,
                         (i * 70 + 8, (i % 4) * 70 + 8, 52, 52))
        pygame.draw.rect(container_obj.total_image, colors.white,
                         (i * 70 + 8, (i % 4) * 70 + 8, 52, 52), 1)

    # ---------------------------------------------------------- Menu panel
    add_panel((440, 55, 400, 250), 'MenuButton / Menu')
    menu_button_status = label.Label(labels_group, 'MenuButton: none', (455, 236), align='left',
                                     tag='menu_button_status')
    menu_status = label.Label(labels_group, 'Menu: none', (455, 260), align='left', tag='menu_status')
    menu_button = menu.MenuButton(
        (455, 88), (160, 32), 'Dropdown Menu',
        menu_texts=['Item 0', 'Item 1', menu.Menu.SEPARATOR, 'Item 2', 'Item 3'],
        menu_line_height=24,
        tag='demo_menu_button',
    )

    @menu_button.command()
    def on_menu_button(index):
        set_text_if_changed(menu_button_status, f'MenuButton item: {index}')

    standalone_menu = menu.Menu((645, 88), (180, 195), bg_color=colors.white, line_height=24)
    standalone_menu.set_read_mode('list')
    standalone_menu.set_element(
        [f'Menu entry {i}' for i in range(5)]
        + [menu.Menu.SEPARATOR]
        + [f'Menu entry {i}' for i in range(5, 12)]
    )

    @standalone_menu.command()
    def on_menu(index):
        set_text_if_changed(menu_status, f'Menu index: {index}')

    # ---------------------------------------------------------- Text panel
    add_panel((440, 315, 400, 360), 'Text editor (multi-line, selection, clipboard)')
    editor = text.Text((455, 345), (370, 292), bg_color=(252, 252, 252), tag='demo_text')
    editor.set_text(
        'mypgui Text editor\n'
        'Click here and type. Enter creates a new line.\n'
        'Shift + arrow keys select text, Ctrl+C / Ctrl+V use clipboard.\n'
        'Drag the scrollbars or use the mouse wheel.\n'
        '中文输入测试\n'
        + '\n'.join(f'Line {i:02d}: the quick brown fox jumps over the lazy dog.' for i in range(1, 16))
    )
    text_status = label.Label(labels_group, '', (455, 646), align='left', tag='text_status')

    @editor.when_typing()
    def on_text_typing():
        set_text_if_changed(text_status, f'Text: {len(editor.get_text())} chars, {len(editor.lines)} lines')

    set_text_if_changed(text_status, f'Text: {len(editor.get_text())} chars, {len(editor.lines)} lines')

    # --------------------------------------------------- ScrollButton panel
    add_panel((440, 685, 400, 95), 'ScrollButton')
    scroll_v = scroll_button.ScrollButton((455, 717), (14, 55), 180, 1, None, colors.gray,
                                          (222, 228, 238), tag='demo_scroll_v')
    circle_thumb = pygame.Surface((24, 24), pygame.SRCALPHA)
    circle_thumb.fill((0, 0, 0, 0))
    pygame.draw.circle(circle_thumb, colors.blue, (12, 12), 12)
    pygame.draw.circle(circle_thumb, colors.white, (12, 12), 12, 1)
    scroll_h = scroll_button.ScrollButton((485, 738), (220, 14), 500, 0, circle_thumb, colors.gray,
                                          (222, 228, 238), tag='demo_scroll_h')
    scroll_status = label.Label(labels_group, 'Scroll: (0, 0)', (720, 720), align='left',
                                tag='scroll_status')

    # --------------------------------------------------------- Image panel
    add_panel((860, 55, 400, 225), 'Image / Gif')
    image_source_a = make_grid_surface(96, 64)
    image_source_b = pygame.Surface((96, 64), pygame.SRCALPHA)
    image_source_b.fill((250, 240, 220, 255))
    pygame.draw.circle(image_source_b, colors.red, (48, 32), 24)
    pygame.draw.rect(image_source_b, colors.blue, (8, 8, 80, 48), 2)
    rounded_a = surface.round_corner_surface(image_source_a, 12, fxaa=True)
    rounded_b = surface.round_corner_surface(image_source_b, 12, fxaa=True)

    rounded_image = image.Image((875, 95), rounded_a, tag='demo_rounded_image')
    scaled_image = image.Image((990, 95), image_source_a, scale=(0.5, 0.5), tag='demo_scaled_image')
    caption_label = label.Label(labels_group, 'rounded / scaled (0.5) / gif', (875, 170),
                                align='left', tag='image_caption')
    swap_state = [0]
    swap_button = button.Button(None, (875, 196), (130, 30), text='Swap image', tag='swap_image_button')

    @swap_button.command()
    def swap_image():
        swap_state[0] = 1 - swap_state[0]
        rounded_image.update_image(rounded_b if swap_state[0] else rounded_a)

    gif_sheet, gif_rect = make_gif_sheet()
    gif_obj = gif_module.Gif(gif_sheet, gif_rect, tot_time=2.0, model='recycle')
    gif_obj.rect.topleft = (1105, 95)
    gif_obj.play()

    # --------------------------------------------------------- Layer panel
    add_panel((860, 290, 400, 175), 'dynamicLayer / Layer / constLayer')
    dynamic_layer = layer.dynamicLayer((875, 322), (120, 125), bg_color=(232, 242, 255),
                                       tag='demo_dynamic_layer')

    @dynamic_layer.update_method()
    def draw_dynamic_layer(rect, h):
        circle_x = int(60 + 32 * math.sin(h * 0.05))
        circle_y = int(62 + 30 * math.cos(h * 0.07))
        pygame.draw.circle(dynamic_layer.image, colors.orange, (circle_x, circle_y), 13)
        pygame.draw.circle(dynamic_layer.image, colors.white, (circle_x, circle_y), 13, 1)

    motion_layer = layer.Layer((1005, 322), (120, 125), bg_color=(255, 244, 232),
                               tag='demo_motion_layer')

    @motion_layer.update_method()
    def draw_motion_layer(rect, h):
        x = 12 + (h * 2) % 76
        pygame.draw.rect(motion_layer.image, colors.green, (x, 36, 20, 48))
        pygame.draw.rect(motion_layer.image, colors.dark_green, (x, 36, 20, 48), 1)

    const_layer = layer.constLayer((1135, 322), (120, 125), bg_color=(232, 250, 236),
                                   tag='demo_const_layer')
    pygame.draw.circle(const_layer.image, colors.purple, (60, 62), 24)

    # ---------------------------------------------------- BloodBar/Flash
    add_panel((860, 475, 400, 205), 'BloodBar / Flash')
    blood_value = [100]
    blood_left = blood_bar.BloodBar((875, 540), (170, 20), 100, align='left', title='HP',
                                    minute_speed=0.05, tag='demo_blood_left')
    blood_right = blood_bar.BloodBar((1065, 540), (170, 20), 100, align='right', title='HP (right)',
                                     minute_speed=0.05, tag='demo_blood_right')
    blood_status = label.Label(labels_group, 'Blood: 100 / 100', (875, 620), align='left',
                               tag='blood_status')
    flash_caption = label.Label(labels_group, 'Flash area', (1130, 655), align='left',
                                tag='flash_caption')
    flash = cartoon.Flash((1095, 612), (120, 38), colors.yellow, speed=60, replay_time=2,
                          tag='demo_flash')

    damage_button = button.Button(None, (875, 574), (100, 30), text='Damage -15',
                                  tag='damage_button')
    heal_button = button.Button(None, (985, 574), (100, 30), text='Heal +10', tag='heal_button')
    flash_button = button.Button(None, (1095, 574), (100, 30), text='Play Flash',
                                 tag='flash_button')

    @damage_button.command()
    def damage_blood():
        blood_value[0] = max(0, blood_value[0] - 15)
        blood_left.update_blood(blood_value[0])
        blood_right.update_blood(blood_value[0])

    @heal_button.command()
    def heal_blood():
        blood_value[0] = min(100, blood_value[0] + 10)
        blood_left.update_blood(blood_value[0])
        blood_right.update_blood(blood_value[0])

    @flash_button.command()
    def play_flash():
        flash.play()

    # ------------------------------------------------------- Windows panel
    add_panel((860, 690, 400, 95), 'windows (informationWindow / questionWindow)')
    window_status = label.Label(labels_group, 'Window: -', (875, 760), align='left',
                                tag='window_status')
    info_btn = button.Button(None, (875, 720), (120, 30), text='Info Window',
                             image=basic_res.window11_button_bg, tag='info_button')
    question_btn = button.Button(None, (1005, 720), (120, 30), text='Question',
                                 image=basic_res.window11_button_bg, tag='question_button')

    info_window = windows.informationWindow(
        (340, 190), (240, 170), title='Information',
        information='informationWindow\nClick OK or the close button.',
    )
    info_yes = [False]

    @info_window.command()
    def on_info_yes():
        info_yes[0] = True

    question_window = windows.questionWindow(
        (360, 200), (240, 150), title='Question', question='Do you like mypgui?',
    )

    @info_btn.command()
    def open_info_window():
        info_yes[0] = False
        mouse_.update_pos(pygame.mouse.get_pos())
        info_window.run(screen, mouse_)
        set_text_if_changed(window_status, 'Info: OK' if info_yes[0] else 'Info: closed')

    @question_btn.command()
    def open_question_window():
        mouse_.update_pos(pygame.mouse.get_pos())
        result = question_window.run(screen, mouse_)
        set_text_if_changed(window_status, f'Question: {result}')

    # ------------------------------------------------------------ main loop
    frame_count = 0
    running = True
    smoke_frames = 8 if smoke else None
    while running:
        event.update_event()
        if pygame.QUIT in event.get_event():
            running = False
            break
        if event.has_event(pygame.KEYDOWN) and event.event_datas[pygame.KEYDOWN].key == pygame.K_ESCAPE:
            running = False
            break

        if event.has_event(pygame.VIDEORESIZE):
            screen = pygame.display.get_surface()
            canvas = pygame.Surface(screen.get_size()).convert()

        mouse_.update()
        canvas.fill((226, 232, 240))
        draw_panels(canvas, panels)

        labels_group.update(canvas)
        paragraphs_group.update(canvas)
        set_text_if_changed(header_signal_label, f'Signal: {signal_box.get_signal()}')

        # Frame demo
        demo_frame.update(canvas, mouse_)
        demo_group.update(demo_frame.image, mouse_)
        demo_frame.draw(canvas)

        # Entry panel
        name_entry.update(canvas, mouse_)
        password_entry.update(canvas, mouse_)
        readonly_entry.update(canvas, mouse_)

        # Select panel
        select_rect.update(canvas, mouse_)
        select_btn.update(canvas, mouse_)
        select_group.update(canvas, mouse_)
        set_text_if_changed(
            select_status,
            f'Select: rect={select_rect.get_selected()} button={select_btn.get_selected()} '
            f'group={select_group.get_selected_texts()}',
        )

        # Container
        container_obj.update(canvas, mouse_)

        # Menu panel
        menu_button.update(canvas, mouse_)
        standalone_menu.update(canvas, mouse_)

        # Text editor
        editor.update(canvas, mouse_)

        # Scroll buttons
        scroll_v.update(canvas, mouse_)
        scroll_h.update(canvas, mouse_)
        set_text_if_changed(
            scroll_status,
            f'Scroll: v={int(scroll_v.get_pos())} h={int(scroll_h.get_pos())}',
        )

        # Images / Gif
        rounded_image.update(canvas)
        scaled_image.update(canvas)
        swap_button.update(canvas, mouse_)
        gif_obj.update(canvas, mouse_)

        # Layers
        dynamic_layer.update(canvas, mouse_)
        motion_layer.update(canvas, mouse_)
        const_layer.update(canvas, mouse_)

        # BloodBar / Flash
        blood_left.update(canvas)
        blood_right.update(canvas)
        damage_button.update(canvas, mouse_)
        heal_button.update(canvas, mouse_)
        flash_button.update(canvas, mouse_)
        pygame.draw.rect(canvas, (205, 210, 220), (1095, 612, 120, 38), 1)
        flash.update(canvas, mouse_)
        set_text_if_changed(
            blood_status,
            f'Blood: {blood_left.target_blood:.0f} / {blood_left.max_blood:.0f} '
            f'(trail {blood_left.now_blood:.0f})',
        )

        # Window buttons
        info_btn.update(canvas, mouse_)
        question_btn.update(canvas, mouse_)

        fps_.update(canvas, mouse_)
        screen.blit(canvas, (0, 0))
        pygame.display.flip()

        frame_count += 1
        if smoke_frames is not None and frame_count >= smoke_frames:
            break

    pygame.quit()
    return True


def main():
    run_manual_test(smoke='--smoke' in sys.argv)


if __name__ == '__main__':
    main()
