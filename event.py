import sys

import pygame

add_queue = []
current_event = []
current_event_set = set()
key_queue = []
event_datas = {}
mouse_buttons = [False, False, False]
mouse_target = None
mouse_target_layer = None


def get_event_type(event):
    return event.type


def del_event(event):
    global current_event
    if event in current_event:
        current_event.remove(event)
    current_event_set.discard(event)
    event_datas.pop(event, None)


def update_event(events=None) -> None:
    global current_event
    global current_event_set
    global add_queue
    global key_queue
    global mouse_buttons
    global mouse_target
    global mouse_target_layer

    current_event.clear()
    current_event_set.clear()
    key_queue.clear()
    event_datas.clear()
    mouse_target = None
    mouse_target_layer = None
    if events is not None:
        event_list = events
    else:
        event_list = pygame.event.get()
    for i in event_list:
        event_datas[i.type] = i
        if i.type not in current_event_set:
            current_event.append(i.type)
            current_event_set.add(i.type)
        if i.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            button = getattr(i, 'button', 0)
            if 0 < button <= len(mouse_buttons):
                mouse_buttons[button - 1] = i.type == pygame.MOUSEBUTTONDOWN
        elif i.type == getattr(pygame, 'WINDOWFOCUSLOST', -1):
            mouse_buttons[:] = [False, False, False]
    if add_queue:
        for event_type in add_queue:
            if event_type not in current_event_set:
                current_event.append(event_type)
                current_event_set.add(event_type)
    add_queue.clear()


def add_event(event):
    global add_queue
    add_queue.append(event)


def has_event(event_type):
    """Return whether this frame contains the given event type."""
    return event_type in current_event_set


def is_mouse_button_down(button=1):
    """Return the cached button state without querying SDL for every widget."""
    return bool(mouse_buttons[button - 1]) if 0 < button <= len(mouse_buttons) else False


def set_mouse_target(target, layer=0):
    """Set the topmost component that owns this frame's mouse press."""
    global mouse_target
    global mouse_target_layer
    if mouse_target_layer is None or layer >= mouse_target_layer:
        mouse_target = target
        mouse_target_layer = layer


def is_mouse_target(target):
    """Return whether target is the component selected for this frame's press."""
    return mouse_target is target


def has_mouse_target():
    return mouse_target is not None


def handle_exit(exit_code=0):
    if pygame.QUIT in current_event:
        pygame.quit()
        sys.exit(exit_code)


# 模块内直接调用current_event以节约内存
# 模块外调用get_event()更安全
def get_event():
    return current_event
