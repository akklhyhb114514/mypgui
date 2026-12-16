import os
import sys
import warnings

import pygame

image_type = ('.png', '.bmp', '.gif', '.jpg', '.jpeg')
music_type = ('.wav', '.mp3', '.ogg', '.flac')
text_type = ('.txt', '.json')
word_type = ('.doc', '.docx', '.rtf')


class resourceManger:

    def __init__(self):
        self.resource_path = self.get_current_path()
        self.resources = {}

    def get_resource(self, name):
        return self.resources[name]

    def set_name(self, name_old, name_new):
        # 1. 先判断旧键是否存在，避免KeyError
        if name_old not in self.resources:
            warnings.warn(f'不存在{name_old}文件!', RuntimeWarning)
            return False
        if name_new in self.resources:
            warnings.warn(f'{name_new}已存在!', RuntimeWarning)
            return False
        # 2. 取出旧键对应的值，赋值给新键
        self.resources[name_new] = self.resources.pop(name_old)
        return True

    def load_resources(self, path):
        '''
        递归导入path目录下的全部可识别资源,并按“相对resource_path的路径+文件名”作为字典键
        :param path: 资源文件夹相对当前主文件夹的位置
        '''
        target_path = os.path.join(self.resource_path, path)
        if not os.path.isdir(target_path):
            return

        for root, dirs, files in os.walk(target_path):
            dirs.sort()
            files.sort()
            for file_name in files:
                full_path = os.path.join(root, file_name)
                if not os.path.isfile(full_path):
                    continue

                if self.match_type(image_type, file_name):
                    rel_path = os.path.relpath(full_path, self.resource_path)
                    key = rel_path.replace(os.sep, '/')
                    self.resources[key] = pygame.image.load(full_path).convert_alpha()
                elif self.match_type(music_type, file_name):
                    if not pygame.mixer.get_init():
                        pygame.mixer.init()
                    rel_path = os.path.relpath(full_path, self.resource_path)
                    key = rel_path.replace(os.sep, '/')
                    self.resources[key] = pygame.mixer.Sound(full_path)
                elif self.match_type(text_type, file_name):
                    rel_path = os.path.relpath(full_path, self.resource_path)
                    key = rel_path.replace(os.sep, '/')
                    with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                        self.resources[key] = f.read()
                elif self.match_type(word_type, file_name):
                    rel_path = os.path.relpath(full_path, self.resource_path)
                    key = rel_path.replace(os.sep, '/')
                    self.resources[key] = full_path

    @staticmethod
    def match_type(types: tuple[str], string: str) -> bool:
        for t in types:
            if string.lower().endswith(t.lower()):
                return True
        return False

    @staticmethod
    def get_current_path():
        """获取资源文件的绝对路径"""
        # PyInstaller 创建临时文件夹，将路径存储在 _MEIPASS 中
        return getattr(sys, '_MEIPASS', os.path.abspath("."))


resourceManager = resourceManger
