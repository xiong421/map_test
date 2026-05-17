# -*- coding: utf-8 -*-
"""
@Time ： 2023/3/5 15:47
@Auth ： 大雄
@File ：windows.py
@IDE ：PyCharm
@Email:3475228828@qq.com
@func:功能
"""
import time
import ctypes
import ctypes.wintypes as wintypes

from dxGame.dx_vk_code import vk_to_char
from dxGame import dx_win32con as win32con, Window


class KM_windows:

    # 定义 Windows API 类型
    LRESULT = wintypes.LPARAM  # 在 Windows API 中，LRESULT 是 LONG_PTR
    WPARAM = wintypes.WPARAM  # 无符号整数
    LPARAM = wintypes.LPARAM  # 有符号整数（但通常用作指针）

    # 定义 SendMessage 函数原型
    SendMessageProto = ctypes.WINFUNCTYPE(
        LRESULT,  # 返回值类型
        wintypes.HWND,  # hWnd
        wintypes.UINT,  # Msg
        WPARAM,  # wParam
        LPARAM  # lParam
    )

    # 获取 User32.dll 中的 SendMessageW 函数指针
    SendMessageW = SendMessageProto(("SendMessageW", ctypes.windll.user32))

    # 可选：设置函数参数类型（某些情况下需要显式声明）
    SendMessageW.argtypes = [
        wintypes.HWND,
        wintypes.UINT,
        WPARAM,
        LPARAM
    ]
    SendMessageW.restype = LRESULT


    @staticmethod
    def MAKELONG(low, high):
        return (high << 16) | (low & 0xFFFF)
        
    # 封装成易用的函数
    @staticmethod
    def SendMessage(hWnd, Msg, wParam=0, lParam=0):
        return KM_windows.SendMessageW(hWnd, Msg, wParam, lParam)
    
    def __init__(self, hwnd):
        self.set_delay(0.01,0.01)
        self.x = 0
        self.y = 0
        self.hwnd = hwnd
    def set_delay(self, key_delay=None, mouse_delay=None):
        self.SetKeypadDelay(key_delay * 1000)
        self.SetMouseDelay(mouse_delay *1000)
    # 键盘 ===========================
    def SetKeypadDelay(self, delay=None):
        self.keyboard_delay = 0.01 if delay is None else delay / 1000

    def KeyDownChar(self, key_str):
        self.SendMessage(self.hwnd, win32con.WM_KEYDOWN, vk_to_char(key_str), 0)

    def KeyUpChar(self, key_str):
        self.SendMessage(self.hwnd, win32con.WM_KEYUP, vk_to_char(key_str), 0xC01E0001)

    def KeyPressChar(self, key_str: str):
        self.KeyDownChar(key_str)
        time.sleep(self.keyboard_delay)
        self.KeyUpChar(key_str)

    # def enableRealKeypad(self, enable):
    #     pass

    def SendString(self, hwnd, str_):
        for ch in str_:
            self.SendMessage(hwnd, win32con.WM_CHAR, ord(ch), 0)
            time.sleep(self.keyboard_delay)

    # 鼠标 ===================================
    def LeftDown(self):

        self.SendMessage(self.hwnd, win32con.WM_LBUTTONDOWN, win32con.MK_LBUTTON,
                             self.MAKELONG(self.x, self.y))  # 鼠标按下

    def LeftUp(self):
        self.SendMessage(self.hwnd, win32con.WM_LBUTTONUP, win32con.MK_LBUTTON,
                             self.MAKELONG(self.x, self.y))  # 鼠标按下

    def LeftClick(self):
        self.LeftDown()
        time.sleep(self.mouse_delay)
        self.LeftUp()

    def LeftDoubleClick(self):
        self.LeftClick()
        time.sleep(self.mouse_delay)
        self.LeftClick()

    def RightDown(self):
        self.SendMessage(self.hwnd, win32con.WM_RBUTTONDOWN, win32con.MK_LBUTTON,
                             self.MAKELONG(self.x, self.y))

    def RightUp(self):
        self.SendMessage(self.hwnd, win32con.WM_RBUTTONUP, win32con.MK_LBUTTON,
                             self.MAKELONG(self.x, self.y))

    def RightClick(self):
        self.RightDown()
        time.sleep(self.mouse_delay)
        self.RightUp()

    def SetMouseDelay(self, delay=None):
        self.mouse_delay = 0.03 if delay is None else delay / 1000

    def middleDown(self):
        self.SendMessage(self.hwnd, win32con.WM_MBUTTONDOWN, win32con.MK_LBUTTON,
                             self.MAKELONG(self.x, self.y))

    def MiddleUp(self):
        self.SendMessage(self.hwnd, win32con.WM_MBUTTONUP, win32con.MK_LBUTTON,
                             self.MAKELONG(self.x, self.y))

    def MoveTo(self, x, y):
        self.x,self.y = x,y
        lParam = self.MAKELONG(x, y)
        # 发送 WM_MOUSEMOVE 消息
        self.SendMessage(self.hwnd, win32con.WM_MOUSEMOVE, 0, lParam)

    def WheelDown(self):
        self.SendMessage(self.hwnd, win32con.WM_MOUSEWHEEL, win32con.WHEEL_DELTA * -1,
                             self.MAKELONG(self.x, self.y))

    def WheelUp(self):
        self.SendMessage(self.hwnd, win32con.WM_MOUSEWHEEL, win32con.WHEEL_DELTA * 1,
                             self.MAKELONG(self.x, self.y))

    def HotKey(self, key_list, interval=None):
        if not interval:
            interval = self.keyboard_delay
        for key in key_list:
            self.KeyDownChar(key)
            time.sleep(interval)
        for key in key_list[::-1]:
            self.KeyUpChar(key)
            time.sleep(interval)
    def GetCurrMousePos(self):
        now_x, now_y = Window.GetCursorPos()
        x, y = Window.ScreenToClient(self.hwnd, now_x, now_y)
        return x,y

    def slide(self,x1,y1,x2,y2,delay):
        self.MoveTo(x1,y1)
        self.LeftDown()
        time.sleep(0.1)
        self.MoveTo(x2,y2)
        time.sleep(0.1)
        self.LeftUp()
        time.sleep(delay)


    # def keyPressStr(self, key_list, interval=None):
    #     """
    #     支持两种格式，一种是"a,b,c",一种是["a","b","c"],或("a","b","c")等可迭代对象
    #     :param key_list:
    #     :return:
    #     """
    #     if not interval:
    #         interval = self.mouse_delay
    #     if isinstance(key_list, str):
    #         for key in key_list.split(","):
    #             self.keyPressChar(key)
    #             time.sleep(interval)
    #     else:
    #         for key in key_list:
    #             self.keyPressChar(key)
    #             time.sleep(interval)

    # def enableRealMouse(self, enable, mousedelay, mousestep):
    #     pass
