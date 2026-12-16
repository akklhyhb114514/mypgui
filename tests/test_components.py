import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pygame
from unittest import mock

pygame.init()

from mypgui import button, event, frame, image, label, layer, menu, mouse, paragraph, select_button, scroll_button, text
from mypgui.container import Container


class MypguiComponentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.screen = pygame.display.set_mode((320, 240))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_child_layout_uses_parent_surface(self):
        parent = frame.Frame((10, 20), (100, 80))
        child = button.Button(
            None,
            ('right - 5', 'bottom - 7'),
            (20, 10),
            parent=parent,
        )
        parent.add(child)

        self.assertEqual(child.rect.topleft, (75, 63))
        self.assertEqual(child.get_absolute_rect().topleft, (85, 83))
        self.assertIs(parent.find(child.tag), child)

    def test_component_without_parent_uses_display_surface(self):
        component = button.Button(None, (5, 6), (20, 10))

        self.assertIs(component.parent, self.screen)
        self.assertEqual(component.get_absolute_rect().topleft, (5, 6))

    def test_button_collision_uses_recursive_parent_coordinates(self):
        parent = frame.Frame((40, 30), (100, 80))
        child = button.Button(None, (10, 15), (20, 10), parent=parent)
        parent.add(child)
        pointer = mouse.Mouse()

        pointer.update_pos((55, 50))
        self.assertTrue(child.is_clicked(pointer))
        pointer.update_pos((25, 20))
        self.assertFalse(child.is_clicked(pointer))

    def test_button_resize_updates_surface_and_collision_rect(self):
        parent = layer.constLayer((0, 0), (200, 100))
        child = button.Button(None, (0, 0), ('width / 2', 'height / 2'), parent=parent)
        parent.image = pygame.Surface((400, 200), pygame.SRCALPHA)
        event.update_event([pygame.event.Event(pygame.VIDEORESIZE, {'w': 400, 'h': 200})])

        child.do_resize(parent.image)

        self.assertEqual(child.image.get_size(), (200, 100))
        self.assertEqual(child.rect.size, (200, 100))

    def test_button_resize_preserves_text_alignment(self):
        for align in ('left', 'center', 'right'):
            with self.subTest(align=align):
                child = button.Button(None, (0, 0), (100, 40), text='OK', align=align)
                child.set_size((200, 100))
                text_width = child.paragraph.image.get_width()
                expected_x = {
                    'left': 0,
                    'center': 200 // 2 - text_width // 2,
                    'right': 200 - text_width,
                }[align]

                self.assertEqual(child.paragraph.rect.x, expected_x)

    def test_calculator_button_collision_uses_screen_coordinates(self):
        from calcular_page import calcularPage

        page = calcularPage((36, 0), ('width - 36', 'height'))
        pointer = mouse.Mouse()
        first_button = page.button_list[0]
        pointer.update_pos((page.rect.x + first_button.rect.x + 1, first_button.rect.y + 1))
        event.update_event([])

        page.update(self.screen, pointer)

        self.assertTrue(first_button.mouse_on)

    def test_destroy_unlinks_from_parent_and_group(self):
        parent = frame.Frame((0, 0), (100, 80))
        group = button.buttonGroup()
        child = button.Button(group, (0, 0), (20, 10), parent=parent)
        parent.add(child)

        self.assertTrue(child.destroy())
        self.assertFalse(child.destroy())
        self.assertNotIn(child, parent.son_list)
        self.assertNotIn(child.tag, parent.sons)
        self.assertNotIn(child, group.son_list)
        self.assertNotIn(child.tag, group.sons)

    def test_container_without_scrollbars_updates(self):
        component = Container((0, 0), (100, 80), (100, 80), show_scroll=(False, False))
        pointer = mouse.Mouse()

        component.update(self.screen, pointer)

        self.assertIsNone(component.scroll_button_x)
        self.assertIsNone(component.scroll_button_y)

    def test_paragraph_initializes_and_updates_text(self):
        text = paragraph.Paragraph(None, 'first', (10, 12))
        initial_size = text.rect.size

        text.update_text('a longer paragraph')

        self.assertGreater(initial_size[0], 0)
        self.assertGreater(initial_size[1], 0)
        self.assertNotEqual(text.rect.size, initial_size)
        self.assertEqual(text.text, 'a longer paragraph')

    def test_image_scales_surface_during_initialization(self):
        source = pygame.Surface((40, 20), pygame.SRCALPHA)
        component = image.Image((0, 0), source, scale=(0.5, 0.5))

        self.assertEqual(component.image.get_size(), (20, 10))
        self.assertEqual(component.rect.size, (20, 10))

    def test_image_without_initial_source_resizes_when_image_is_set(self):
        component = image.Image((36, 'bottom'), None, scale=(1.0, 1.0))
        source = pygame.Surface((48, 34), pygame.SRCALPHA)

        component.update_image(source)

        self.assertEqual(component.image.get_size(), (48, 34))
        self.assertEqual(component.rect.size, (48, 34))
        self.assertEqual(component.rect.bottom, self.screen.get_height())

    def test_image_replacement_updates_auto_size(self):
        component = image.Image((0, 0), pygame.Surface((20, 10)), scale=(0.5, 0.5))

        component.update_image(pygame.Surface((40, 30)))

        self.assertEqual(component.image.get_size(), (20, 15))
        self.assertEqual(component.rect.size, (20, 15))

    def test_select_rect_can_toggle_selection(self):
        component = select_button.selectRect((0, 0), width=24)

        self.assertFalse(component.get_selected())
        component.flip()
        self.assertTrue(component.get_selected())
        component.flip()
        self.assertFalse(component.get_selected())

    def test_layer_runs_registered_update_method(self):
        component = layer.Layer((0, 0), (40, 30))
        calls = []

        @component.update_method()
        def update_layer(rect, height):
            calls.append((rect.topleft, height))

        component.update(self.screen)

        self.assertEqual(calls, [((0, 0), 0)])
        self.assertEqual(component.h, 1)

    def test_scroll_button_converts_scroll_distance(self):
        component = scroll_button.ScrollButton((0, 0), (10, 100), 200)

        component.update_now_pos(10)

        self.assertEqual(component.get_pos(), 20)
        self.assertEqual(component.button.parent, component)

    def test_menu_button_click_toggles_menu(self):
        component = menu.MenuButton((0, 0), (100, 30), 'open', menu_texts=['item'])

        component._on_click_func()

        self.assertTrue(component.show_menu)
        self.assertFalse(component.menu._hide)

    def test_menu_set_element_detects_sequence_mode(self):
        component = menu.Menu((0, 0), (100, 100))

        component.set_element(['item'])

        self.assertEqual(component.mode, 'list')
        self.assertEqual(component.elements, ['item'])

    def test_menu_list_mode_rebuilds_rows(self):
        component = menu.Menu((0, 0), (100, 100), line_height=30, separator_height=8)
        component.set_read_mode('list')
        component.add_element('item')
        component.add_element(menu.Menu.SEPARATOR)
        component.add_element('next')

        self.assertEqual(component._row_heights[1], 8)
        self.assertLess(component._row_heights[0], 30)
        self.assertEqual(component._row_heights[0], component._row_heights[2])
        self.assertEqual(component._row_positions[1], component._row_heights[0])
        self.assertEqual(component._row_positions[2], component._row_heights[0] + 8)

    def test_menu_button_moves_menu_with_button(self):
        component = menu.MenuButton((0, 0), (100, 30), 'open', menu_texts=['item'])

        component.set_position((20, 40))
        component._update_menu_position()

        self.assertEqual(component.menu.rect.topleft, (20, 70))

    def test_scroll_button_accepts_wheel_over_parent(self):
        component = menu.Menu((10, 10), (100, 100))
        pointer = mouse.Mouse()
        pointer.update_pos((20, 20))

        self.assertTrue(component.sb_y._is_wheel_in_target(pointer))

    def test_menu_reuses_surface_without_events(self):
        component = menu.Menu((0, 0), (100, 100))
        pointer = mouse.Mouse()

        event.update_event([])
        component.update(self.screen, pointer)
        image = component.image
        component.update(self.screen, pointer)

        self.assertIs(component.image, image)

    def test_text_caches_character_positions(self):
        component = text.Text((0, 0), (100, 80), show_scroll=(False, False))
        component.set_text('cached text')

        component._char_x(0, len(component.lines[0]))
        positions = component._line_char_positions[0]
        component._char_x(0, 2)

        self.assertIs(component._line_char_positions[0], positions)

    def test_text_updates_scrollbars_on_its_own_surface(self):
        component = text.Text((10, 20), (100, 80))
        pointer = mouse.Mouse()
        event.update_event([])

        with mock.patch.object(component.sb_y, 'update') as update_scrollbar:
            component.update(self.screen, pointer)

        update_scrollbar.assert_called_once_with(component.image, pointer)

    def test_text_content_follows_vertical_scrollbar_drag(self):
        component = text.Text((10, 20), (100, 80))
        component.set_text('\n'.join('line' for _ in range(30)))
        pointer = mouse.Mouse()
        scrollbar = component.sb_y
        start = scrollbar.button.get_absolute_rect().center
        end = (start[0], component.rect.y + component._viewport_height - 5)

        with mock.patch.object(pointer, 'set_cursor'):
            pointer.update_pos(start)
            event.update_event([pygame.event.Event(pygame.MOUSEMOTION, {'pos': start, 'rel': (0, 0)})])
            component.update(self.screen, pointer)

            event.update_event([pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': start})])
            component.update(self.screen, pointer)
            self.assertTrue(scrollbar.button_down)

            pointer.update_pos(end)
            event.update_event([pygame.event.Event(pygame.MOUSEMOTION, {'pos': end, 'rel': (0, end[1] - start[1])})])
            component.update(self.screen, pointer)
            self.assertGreater(scrollbar.get_pos(), 0)
            self.assertGreater(component.scroll_y, 0)
            self.assertEqual(component.scroll_y, int(scrollbar.get_pos()))

            event.update_event([pygame.event.Event(pygame.MOUSEBUTTONUP, {'button': 1, 'pos': end})])
            component.update(self.screen, pointer)

    def test_text_content_follows_mouse_wheel(self):
        component = text.Text((10, 20), (100, 80))
        component.set_text('\n'.join('line' for _ in range(30)))
        pointer = mouse.Mouse()
        pointer.update_pos((20, 30))
        event.update_event([pygame.event.Event(pygame.MOUSEWHEEL, {'y': -1, 'x': 0})])

        component.update(self.screen, pointer)

        self.assertGreater(component.scroll_y, 0)
        self.assertEqual(component.scroll_y, int(component.sb_y.get_pos()))

    def test_text_rebuilds_scrollbar_lengths_when_lines_change(self):
        component = text.Text((0, 0), (100, 80))
        viewport_width = component._viewport_width
        viewport_height = component._viewport_height

        component.set_text('x' * 200)
        wide_length = component.sb_x.total_length

        component.set_text('short\n' * 20)

        self.assertEqual(component.sb_y.total_length, component._content_height)
        self.assertEqual(component.sb_x.total_length,
                         max(component._content_width + component.cursor_width + 1, viewport_width))
        self.assertNotEqual(wide_length, component.sb_x.total_length)
        self.assertEqual(component.sb_y.size[1], viewport_height)
        self.assertEqual(component.sb_x.size[0], viewport_width)

    def test_entry_ctrl_c_copies_selected_text(self):
        from mypgui import entry

        component = entry.Entry((0, 0), (100, 30))
        component.set_text('hello')
        component.set_cursor_by_index(4)
        component.down_cursor = 1
        component.show_select_rect = True
        pointer = mouse.Mouse()
        event.update_event([pygame.event.Event(pygame.KEYDOWN, {'key': pygame.K_c, 'mod': pygame.KMOD_CTRL})])

        with mock.patch.object(pygame.scrap, 'get_init', return_value=True), \
                mock.patch.object(pygame.scrap, 'put') as clipboard_put:
            component.update(self.screen, pointer)

        clipboard_put.assert_called_once_with(pygame.SCRAP_TEXT, b'ell\0')

    def test_entry_ctrl_v_replaces_selected_text(self):
        from mypgui import entry

        component = entry.Entry((0, 0), (100, 30))
        component.set_text('hello')
        component.set_cursor_by_index(4)
        component.down_cursor = 1
        component.show_select_rect = True
        pointer = mouse.Mouse()
        event.update_event([pygame.event.Event(pygame.KEYDOWN, {'key': pygame.K_v, 'mod': pygame.KMOD_CTRL})])

        with mock.patch.object(pygame.scrap, 'get_init', return_value=True), \
                mock.patch.object(pygame.scrap, 'get', return_value=b'X\0'):
            component.update(self.screen, pointer)

        self.assertEqual(component.get_text(), 'hXo')

    def test_text_ctrl_c_copies_selected_text(self):
        component = text.Text((0, 0), (100, 80), show_scroll=(False, False))
        component.set_text('hello\nworld')
        component.anchor = 2
        component._move_cursor(8, True)
        component._focused = True
        pointer = mouse.Mouse()
        event.update_event([pygame.event.Event(pygame.KEYDOWN, {'key': pygame.K_c, 'mod': pygame.KMOD_CTRL})])

        with mock.patch.object(pygame.scrap, 'get_init', return_value=True), \
                mock.patch.object(pygame.scrap, 'put') as clipboard_put:
            component.update(self.screen, pointer)

        clipboard_put.assert_called_once_with(pygame.SCRAP_TEXT, b'llo\nwo\0')

    def test_text_ctrl_v_replaces_selected_text(self):
        component = text.Text((0, 0), (100, 80), show_scroll=(False, False))
        component.set_text('hello\nworld')
        component.anchor = 2
        component._move_cursor(8, True)
        component._focused = True
        pointer = mouse.Mouse()
        event.update_event([pygame.event.Event(pygame.KEYDOWN, {'key': pygame.K_v, 'mod': pygame.KMOD_CTRL})])

        with mock.patch.object(pygame.scrap, 'get_init', return_value=True), \
                mock.patch.object(pygame.scrap, 'get', return_value=b'X\0'):
            component.update(self.screen, pointer)

        self.assertEqual(component.get_text(), 'heXrld')

    def test_label_can_be_added_to_label_group(self):
        from mypgui import label

        group = label.labelGroup()
        component = label.Label(group, 'hello', (10, 20), align='left')

        self.assertIn(component, group.son_list)
        self.assertEqual(component.rect.topleft, (10, 20))

    def test_label_position_uses_alignment_anchor(self):
        from mypgui import label

        component = label.Label(None, 'x', ('mid', 'mid'), align='center')

        self.assertEqual(component.rect.center, (self.screen.get_width() // 2, self.screen.get_height() // 2))

    def test_select_button_initializes_and_lays_out_children(self):
        component = select_button.selectButton((10, 10), 24, 'test')

        self.assertGreater(component.size[0], 24)
        self.assertEqual(component.select_rect.rect.topleft, (0, component.select_rect.rect.y))
        self.assertEqual(component.select_rect.get_absolute_rect().x, 10)
        self.assertEqual(component.label.rect.x, 24 + component.SEPARATE_PX)

    def test_select_group_layout_and_max_selected(self):
        component = select_button.selectGroup((0, 0), ['a', 'b'], 24, max_selected=1)
        first, second = component.select_buttons

        self.assertEqual(second.rect.y, first.rect.y + first.size[1] + component.SEPARATE_PX)
        first.select_rect.flip()
        component.check_selected()
        self.assertTrue(first.get_selected())
        self.assertTrue(second.select_rect.disabled)
        first.select_rect.flip()
        component.check_selected()
        self.assertFalse(second.select_rect.disabled)

    def test_frame_without_size_updates_and_draws_children(self):
        component = frame.Frame((0, 0), None)
        child = button.Button(None, (0, 0), (20, 10))
        component.add(child)

        component.update(self.screen, mouse.Mouse())
        component.draw(self.screen)

        self.assertIsNone(component.size)

    def test_frame_resize_rebuilds_surface(self):
        component = frame.Frame((0, 0), ('width', 'height'))
        event.update_event([])
        component._when_window_resize_func(self.screen)

        self.assertEqual(component.image.get_size(), component.size)
        self.assertEqual(component.rect.size, component.size)

    def test_button_disable_enable_does_not_darken_background(self):
        component = button.Button(None, (0, 0), (40, 20), bg_color=(200, 200, 200))
        before = component.bg_image.get_at((5, 5))
        component.disable()
        component.enable()

        self.assertEqual(component.bg_image.get_at((5, 5)), before)

    def test_button_img_size_uses_image_dimensions(self):
        source = pygame.Surface((30, 20), pygame.SRCALPHA)
        component = button.Button(None, (0, 0), ('img', 'img'), image=source)

        self.assertEqual(component.size, (30, 20))
        self.assertEqual(component.image.get_size(), (30, 20))

    def test_blood_bar_right_align_and_mid_layer_reach_target(self):
        from mypgui import blood_bar

        component = blood_bar.BloodBar((0, 0), (100, 20), 100, align='right', minute_speed=0.1)
        component.update_blood(25)
        for _ in range(20):
            component.update_mid_layer()

        self.assertEqual(component.fg_rect.x, 75)
        self.assertEqual(component.mid_image.get_width(), 25)
        self.assertEqual(component.mid_rect.x, 75)
        self.assertEqual(component.now_blood, 25)

    def test_string_solver_edit_functions(self):
        from mypgui import string_solver

        self.assertEqual(string_solver.insert_string('abc\nb', 'd', 1, 0), 'adbc\nb')
        self.assertEqual(string_solver.delete_string('abcdef', 1, 0, 1), 'acdef')
        self.assertEqual(string_solver.replace_string('abcdef', 'X', 1, 0, 1), 'aXcdef')

    def test_entry_with_label_absolute_rect(self):
        from mypgui import entry

        component = entry.EntryWithLabel((100, 50), (100, 30), 'acc:', 10)

        self.assertEqual(component.label.get_absolute_rect().topleft, (100, 50))
        self.assertEqual(component.entry.get_absolute_rect().topleft,
                         (100 + component.label.rect.width + 10, 50))

    def test_menu_set_position_updates_real_rect(self):
        component = menu.Menu((0, 0), (100, 100))
        component.set_position((50, 60))
        pointer = mouse.Mouse()
        pointer.update_pos((200, 200))

        self.assertEqual(component.real_rect.topleft, (50, 60))
        self.assertFalse(component.is_mouse_in(pointer))

    def test_text_shift_down_extends_selection(self):
        component = text.Text((0, 0), (100, 80), show_scroll=(False, False))
        component.set_text('hello\nworld')
        component._focused = True
        component._move_cursor(2)
        pointer = mouse.Mouse()
        event.update_event([pygame.event.Event(pygame.KEYDOWN, {'key': pygame.K_DOWN, 'mod': pygame.KMOD_SHIFT})])

        component.update(self.screen, pointer)

        self.assertEqual(component._selection(), [2, 8])

    def test_menu_mouse_hit_uses_absolute_offset(self):
        component = menu.Menu((200, 100), (120, 100))
        component.set_read_mode('list')
        component.set_element(['a', 'b'])
        pointer = mouse.Mouse()
        pointer.update_pos((210, 105))
        event.update_event([pygame.event.Event(pygame.MOUSEMOTION, {'pos': (210, 105), 'rel': (0, 0)})])

        component.update(self.screen, pointer)

        self.assertEqual(component.mouse.rect.topleft, (10, 5))
        self.assertTrue(component.is_mouse_in_paragraph())

    def test_container_scroll_uses_view_image_and_does_not_mutate_total_image(self):
        component = Container((0, 0), (80, 60), (200, 200))
        component.total_image.fill((255, 255, 255))
        pygame.draw.rect(component.total_image, (255, 0, 0), (0, 0, 40, 40))
        original = pygame.image.tostring(component.total_image, 'RGBA')
        pointer = mouse.Mouse()

        pointer.update_pos((300, 230))
        event.update_event([pygame.event.Event(pygame.MOUSEWHEEL, {'x': 0, 'y': -1})])
        component.update(self.screen, pointer)
        self.assertEqual(component.scroll_button_y.get_pos(), 0)

        pointer.update_pos((20, 20))
        event.update_event([pygame.event.Event(pygame.MOUSEWHEEL, {'x': 0, 'y': -1})])
        component.update(self.screen, pointer)
        self.assertGreater(component.scroll_button_y.get_pos(), 0)
        self.assertGreater(component.image_pos[1], 0)
        self.assertEqual(pygame.image.tostring(component.total_image, 'RGBA'), original)

    def test_window_children_real_rects_follow_window_position(self):
        from mypgui import windows

        component = windows.informationWindow((200, 150), (100, 100), information='hello')
        for child in component.button_group.son_list:
            self.assertEqual(child.real_rect, child.get_absolute_rect())

        component.rect.x += 30
        component.rect.y += 20
        component.refresh_children_rects()

        for child in component.button_group.son_list:
            self.assertEqual(child.real_rect, child.get_absolute_rect())
        for child in component.label_group.son_list:
            self.assertEqual(child.real_rect, child.get_absolute_rect())

    def test_destroying_window_buttons_does_not_call_sprite_remove(self):
        from mypgui import windows

        component = windows.questionWindow((200, 150), (100, 100), question='?')
        component.button_group.del_all()

        self.assertEqual(component.button_group.son_list, [])
        self.assertEqual(component.button_group.sons, {})

    def test_dialog_close_keeps_buttons_for_reopen(self):
        from mypgui import windows

        component = windows.questionWindow((200, 150), (100, 100), question='?')
        close_button = component.button_group.find('close_window')
        close_button._on_click_func()

        self.assertTrue(component.hided)
        self.assertGreater(len(component.button_group.son_list), 0)
        self.assertIn('close_window', component.button_group.sons)

        component.show()
        component.refresh_children_rects()
        self.assertFalse(component.hided)
        for child in component.button_group.son_list:
            self.assertEqual(child.real_rect, child.get_absolute_rect())

    def test_sized_frame_update_draws_itself(self):
        canvas = pygame.Surface((100, 60))
        canvas.fill((0, 0, 0))
        component = frame.Frame((10, 10), (40, 30), bg_color=(255, 0, 0))

        component.update(canvas, mouse.Mouse())

        self.assertEqual(canvas.get_at((15, 15))[:3], (255, 0, 0))

    def test_nested_frame_update_draws_child(self):
        canvas = pygame.Surface((100, 60))
        canvas.fill((0, 0, 0))
        outer = frame.Frame((0, 0), (80, 50), bg_color=(0, 255, 0))
        inner = frame.Frame((20, 10), (30, 20), bg_color=(255, 0, 0))
        outer.add(inner)

        outer.update(canvas, mouse.Mouse())

        self.assertEqual(canvas.get_at((25, 15))[:3], (255, 0, 0))
        self.assertEqual(canvas.get_at((5, 5))[:3], (0, 255, 0))

    def test_const_layer_preserves_static_content_across_updates(self):
        component = layer.constLayer((0, 0), (20, 20), bg_color=(10, 20, 30))
        pygame.draw.rect(component.image, (255, 255, 0), (5, 5, 5, 5))
        canvas = pygame.Surface((20, 20))
        canvas.fill((0, 0, 0))

        component.update(canvas, mouse.Mouse())

        self.assertEqual(canvas.get_at((6, 6))[:3], (255, 255, 0))

    def test_gif_update_with_screen_draws_frame(self):
        from mypgui import gif as gif_module

        sheet = pygame.Surface((40, 20))
        sheet.fill((200, 100, 50))
        component = gif_module.Gif(sheet, (10, 10))
        component.rect.topleft = (5, 5)
        component.play()
        canvas = pygame.Surface((40, 30))
        canvas.fill((0, 0, 0))

        component.update(canvas, mouse.Mouse())

        self.assertEqual(canvas.get_at((10, 10))[:3], (200, 100, 50))

    def test_select_components_inside_frame_use_absolute_hit_rect(self):
        container = frame.Frame((100, 80), (180, 120), bg_color=(240, 240, 240))
        component = select_button.selectButton((10, 10), 24, 'Option', parent=container)
        container.add(component)
        pointer = mouse.Mouse()
        pointer.update_pos((100 + 10 + 5, 80 + 10 + 5))

        self.assertTrue(component.select_rect.is_mouse_in(pointer))
        self.assertEqual(component.select_rect.get_absolute_rect().topleft, (110, 90))

    def test_sizeless_frame_position_and_resize_do_not_crash(self):
        component = frame.Frame((0, 0), None)
        component.set_position((10, 12))
        self.assertEqual(component.rect.topleft, (10, 12))
        event.update_event([pygame.event.Event(pygame.VIDEORESIZE, {'size': (320, 240), 'w': 320, 'h': 240})])
        component.update(pygame.Surface((320, 240)), mouse.Mouse())

    def test_entry_cursor_and_selection_edge_cases(self):
        from mypgui import entry

        component = entry.Entry((10, 10), (100, 30))
        component.set_text('abcdef')
        self.assertEqual(component.get_cursor_by_w(1), 0)
        self.assertEqual(component.get_cursor_by_w(1000), len('abcdef'))
        component.set_cursor_by_w(50)
        component.down_cursor = 5
        component.show_select_rect = True
        component.clear()
        self.assertEqual(component.get_text(), '')
        self.assertIsNone(component.cursor)
        component.set_text('abcdef')
        component.set_cursor_by_index(5)
        component.down_cursor = 5
        component.show_select_rect = True
        component.set_text('a')
        self.assertEqual(component.get_text(), 'a')
        component.hold_down()
        with self.assertWarns(RuntimeWarning):
            self.assertFalse(component.reset_cursor())

    def test_gif_frame_uses_full_cell_size(self):
        from mypgui import gif as gif_module

        component = gif_module.Gif(pygame.Surface((120, 40)), (40, 40))
        self.assertEqual(component.image.get_size(), (40, 40))

    def test_scroll_button_clamps_position_when_length_shrinks(self):
        component = scroll_button.ScrollButton((0, 0), (10, 100), 1000, 1)
        component.roll(500)
        component.set_length(100)
        self.assertEqual(component.get_pos(), 0)

    def test_menu_clamps_scroll_when_items_shrink(self):
        component = menu.Menu((0, 0), (120, 60), bg_color=(255, 255, 255))
        component.set_element([f'item {i}' for i in range(30)])
        component.sb_y.roll(100)
        component.update(pygame.Surface((320, 240)), mouse.Mouse())
        component.set_element(['a', 'b'])
        event.update_event([])
        component.update(pygame.Surface((320, 240)), mouse.Mouse())
        self.assertEqual(component.sb_y.get_pos(), 0)
        self.assertEqual(component.image_h, 0)

    def test_frame_move_updates_child_hit_rect_and_labels_do_not_block_buttons(self):
        container = frame.Frame((0, 0), (100, 100), bg_color=(255, 255, 255))
        clicked = []
        component = button.Button(None, (10, 10), (50, 30), text='x')
        component.command()(lambda: clicked.append(1))
        overlay = label.Label(None, 'overlay', (15, 15), align='left', parent=container)
        container.add(component, overlay)
        container.set_position((100, 50))
        pointer = mouse.Mouse()
        pointer.update_pos((115, 65))
        event.update_event([
            pygame.event.Event(pygame.MOUSEMOTION, {'pos': (115, 65), 'rel': (0, 0)}),
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': (115, 65)}),
        ])
        container.update(pygame.Surface((320, 240)), pointer)
        self.assertEqual(clicked, [1])
        self.assertEqual(component.real_rect.topleft, (110, 60))

    def test_select_button_accepts_layout_position(self):
        component = select_button.selectButton((0, 0), 24, 'abc')
        component.set_position(('mid', 'mid'))
        self.assertEqual(component.rect.center, (self.screen.get_width() // 2, self.screen.get_height() // 2))

    def test_menu_hidden_scrollbars_keep_content_clickable(self):
        component = menu.Menu((0, 0), (120, 80), bg_color=(255, 255, 255))
        component.set_element(['a', 'b'])
        component.hide_sb(y=True, x=True)
        pointer = mouse.Mouse()
        pointer.update_pos((117, 50))
        component.transform_mouse_position(pointer)
        self.assertTrue(component.is_mouse_in_paragraph())

    def test_container_hidden_does_not_scroll_and_horizontal_range_matches(self):
        component = Container((0, 0), (100, 100), (500, 100))
        self.assertEqual(component.scroll_button_x._view_length(), 100)
        component.scroll_button_x.roll(10000)
        self.assertEqual(component.scroll_button_x.get_pos(), 400)
        component.hide()
        pointer = mouse.Mouse()
        pointer.update_pos((50, 50))
        event.update_event([pygame.event.Event(pygame.MOUSEWHEEL, {'x': 0, 'y': -3})])
        component.update(pygame.Surface((320, 240)), pointer)
        self.assertEqual(component.scroll_button_y.get_pos(), 0)

    def test_round_corner_fxaa_keeps_rgb_white(self):
        from mypgui import surface

        source = pygame.Surface((20, 20), pygame.SRCALPHA)
        source.fill((255, 255, 255, 255))
        result = surface.round_corner_surface(source, 5, fxaa=True)
        edge = result.get_at((1, 1))
        self.assertEqual(edge[:3], (255, 255, 255))
        self.assertLess(edge[3], 255)

    def test_text_and_entry_with_label_destroy_children(self):
        from mypgui import entry

        editor = text.Text((0, 0), (100, 80))
        scrollbar = editor.sb_y
        editor.destroy()
        self.assertTrue(scrollbar._destroyed)
        wrapper = entry.EntryWithLabel((0, 0), (100, 30), 'label', 10)
        wrapper.destroy()
        self.assertTrue(wrapper.entry._destroyed)
        self.assertTrue(wrapper.label._destroyed)

    def test_blood_bar_hidden_does_not_draw_title(self):
        from mypgui import blood_bar

        component = blood_bar.BloodBar((50, 50), (100, 20), 100, title='TITLE',
                                       bg_color=(0, 0, 0), fg_color=(255, 0, 0))
        component.hide()
        canvas = pygame.Surface((320, 240))
        canvas.fill((255, 255, 255))
        component.update(canvas)
        self.assertEqual(canvas.get_at((60, 25)), (255, 255, 255))

    def test_transparent_color_is_rgba(self):
        from mypgui import colors

        surface_ = pygame.Surface((2, 2), pygame.SRCALPHA)
        surface_.fill(colors.transparent)
        self.assertEqual(surface_.get_at((0, 0)), (0, 0, 0, 0))

    def test_menu_button_closes_after_selecting_item(self):
        selected = []
        component = menu.MenuButton((10, 10), (100, 30), 'open', menu_texts=['a', 'b'])
        component.command()(selected.append)
        component._toggle_menu()
        component.menu.curse = 1
        component.menu.handle_click()
        self.assertEqual(selected, [1])
        self.assertFalse(component.show_menu)
        self.assertTrue(component.menu._hide)


if __name__ == '__main__':
    unittest.main()
