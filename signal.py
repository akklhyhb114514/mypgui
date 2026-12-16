class Signal:

    def __init__(self):
        '''
        提供一个指针便于获取变量状态
        '''
        self.signal = None

    def set_signal(self, signal):
        self.signal = signal

    def get_signal(self):
        return self.signal
