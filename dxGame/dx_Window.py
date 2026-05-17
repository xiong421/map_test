# -*- coding: utf-8 -*-
from dxGame.dx_core import *


class Window:

    @staticmethod
    def ClientToScreen(hwnd, x, y) -> tuple:
        point = ctypes.wintypes.POINT()
        point.x = x
        point.y = y
        is_ok: bool = user32.ClientToScreen(hwnd, ctypes.byref(point))
        if not is_ok:
            raise Exception('call ClientToScreen failed')
        return (point.x, point.y)

    @staticmethod
    def EnumProcess(name) -> str:
        '''需安装psutil'''
        try:
            import psutil
        except:
            raise Exception("called EnumProcess failed:psutil not install")
        ret = []
        for proc in psutil.process_iter():
            pinfo = proc.as_dict(attrs=['pid', 'name', 'create_time'])
            pname = ''
            if pinfo['name'] != None:
                pname = pinfo['name'].upper()
            if name.upper() in pname:
                ret.append((pinfo['pid'], pinfo['create_time']))
        if len(ret) == 0:
            raise Exception("called EnumProcess failed:process not found")
        ret = sorted(ret, key=lambda x: x[1])
        ret = [str(i[0]) for i in ret]
        return ','.join(ret)




    @staticmethod
    def FindWindow(_class, _title) -> int:
        # 定义EnumWindows函数的回调类型
        EnumWindowsProc = ctypes.WINFUNCTYPE(
            ctypes.c_bool,
            ctypes.wintypes.HWND,  # HWND
            ctypes.POINTER(ctypes.wintypes.LPARAM)  # LPARAM
        )

        # 定义返回顶级窗口句柄的列表
        top_level_windows = []

        # 回调函数，将窗口句柄添加到列表中
        def enum_windows_proc(hwnd, lParam):
            top_level_windows.append(hwnd)
            return True

        # 枚举所有顶级窗口
        def enum_top_level_windows():
            user32.EnumWindows(EnumWindowsProc(enum_windows_proc), 0)
            return top_level_windows

        # 调用函数，获取所有顶级窗口句柄
        hwnds = enum_top_level_windows()

        for hwnd in hwnds:
            _title2 = Window.GetWindowTitle(hwnd)
            _class2 = Window.GetWindowClass(hwnd)
            if _title:
                if _title not in _title2:
                    continue
            if _class:
                if _class not in _class2:
                    continue
            # if _title == _title2 and _class == _class2:
            return hwnd


        return 0

    @staticmethod
    def FindWindowEx(parent, class_, title) -> int:
        retArr = []

        def mycallback(hwnd, extra) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True

            if class_:
                class1 = class_.upper()
                class2 = Window.GetWindowClass(hwnd).upper()
                if class1 not in class2:
                    return True
            if title:
                title1 = title.upper()
                title2 = Window.GetWindowTitle(hwnd).upper()
                if title1 not in title2:
                    return True
            retArr.append(hwnd)
            return False

        CMPFUNC = ctypes.WINFUNCTYPE(ctypes.wintypes.BOOL, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
        user32.EnumChildWindows(parent, CMPFUNC(mycallback), 0)
        return retArr

    @staticmethod
    def FindWindowByProcessId(process_id, class_, title) -> int:
        retArr = []

        def mycallback(hwnd, extra) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            lProcessId = ctypes.wintypes.LONG()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(lProcessId))
            if process_id != lProcessId.value:
                return True
            if class_.upper() not in Window.GetWindowClass(hwnd).upper():
                return True
            if title.upper() not in Window.GetWindowTitle(hwnd).upper():
                return True
            retArr.append(hwnd)
            return False

        CMPFUNC = ctypes.WINFUNCTYPE(ctypes.wintypes.BOOL, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
        user32.EnumChildWindows(None, CMPFUNC(mycallback), 0)
        if len(retArr) == 0:
            raise Exception('call FindWindowByProcessId failed:Not Found Window')
        return retArr[0]

    @staticmethod
    def FindWindowByProcess(process_name, class_, title) -> int:
        '''需安装psutil'''
        try:
            import psutil
        except:
            raise Exception("called FindWindowByProcess failed:psutil not install")
        retArr = []

        def mycallback(hwnd, extra) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            lProcessId = Window.GetWindowProcessId(hwnd)
            lProcessName = None
            try:  # 有些进程是无法打开的
                lProcessName = psutil.Process(lProcessId).name()
            except:
                return True
            if (lProcessName == None): lProcessName = ""
            if process_name.upper() not in lProcessName.upper():
                return True
            if class_.upper() not in Window.GetWindowClass(hwnd).upper():
                return True
            if title.upper() not in Window.GetWindowTitle(hwnd).upper():
                return True
            retArr.append(hwnd)
            return False

        CMPFUNC = ctypes.WINFUNCTYPE(ctypes.wintypes.BOOL, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
        user32.EnumChildWindows(None, CMPFUNC(mycallback), 0)
        if len(retArr) == 0:
            raise Exception('call FindWindowByProcessId failed:Not Found Window')
        return retArr[0]

    @staticmethod
    def GetProcessInfo(pid):
        '''需安装psutil'''
        try:
            import psutil
        except:
            raise Exception("called GetProcessInfo failed:psutil not install")
        p = psutil.Process(pid)
        return p.name() + '|' + p.exe() + '|' + str(p.cpu_percent()) + '|' + str(p.memory_info().rss)

    @staticmethod
    def GetWindowClass(hwnd) -> str:
        class_buffter = ctypes.create_string_buffer(''.encode(), 1000)
        length = user32.GetClassNameW(hwnd, class_buffter, 1000)
        if not length:
            return ""
        classStr = class_buffter.raw[:length * 2].decode('utf-16le')
        return classStr

    @staticmethod
    def GetWindowProcessId(hwnd) -> int:
        lProcessId = ctypes.wintypes.LONG()
        is_ok: bool = user32.GetWindowThreadProcessId(hwnd, ctypes.byref(lProcessId))
        if (not is_ok) and kernel32.GetLastError() != 0:
            raise Exception("call GetWindowProcessId failed")
        return lProcessId.value

    @staticmethod
    def GetWindowTitle(hwnd) -> str:
        title_buffer = ctypes.create_string_buffer(''.encode(), 1000)
        length = user32.GetWindowTextW(hwnd, title_buffer, 1000)
        if not length:
            return ""
        title = title_buffer.raw[:length * 2].decode('utf-16le')
        return title

    @staticmethod
    def GetWindowProcessPath(hwnd) -> str:
        '''需安装psutil'''
        try:
            import psutil
        except:
            raise Exception("called GetWindowProcessPath failed:psutil not install")
        process_id = Window.GetWindowProcessId(hwnd)
        p = psutil.Process(process_id)
        return p.exe()

    @staticmethod
    def GetSpecialWindow(flag) -> int:
        if flag == 0:
            return user32.GetDesktopWindow()
        elif flag == 1:
            return user32.FindWindowW("Shell_TrayWnd", 0)
        else:
            raise Exception('call GetSpecialWindow Failed')

    @staticmethod
    def GetForegroundWindow() -> int:
        is_ok: int = user32.GetForegroundWindow()
        if not is_ok:
            raise Exception('call GetForegroundWindow Failed')
        return is_ok

    @staticmethod
    def GetForegroundFocus() -> int:
        wnd: int = Window.GetForegroundWindow()
        if not wnd:
            raise Exception('call GetForegroundFocus Failed')
        SelfThreadId = kernel32.GetCurrentThreadId()
        ForeThreadId = user32.GetWindowThreadProcessId(wnd, 0)
        user32.AttachThreadInput(ForeThreadId, SelfThreadId, True)
        wnd = user32.GetFocus()
        user32.AttachThreadInput(ForeThreadId, SelfThreadId, False)
        if not wnd:
            raise Exception('call GetForegroundFocus Failed')
        return wnd

    @staticmethod
    def GetMousePointWindow() -> int:
        class POINT(ctypes.Structure):
            _fields_ = [
                ("x", ctypes.wintypes.LONG),
                ("y", ctypes.wintypes.LONG)
            ]

        point = POINT()
        user32.GetCursorPos(ctypes.byref(point))
        hwnd = user32.WindowFromPoint(point)
        if not hwnd:
            raise Exception('call GetMousePointWindow failed')
        return hwnd

    @staticmethod
    def GetCursorPos():
        class POINT(ctypes.Structure):
            _fields_ = [
                ("x", ctypes.wintypes.LONG),
                ("y", ctypes.wintypes.LONG)
            ]

        point = POINT()
        user32.GetCursorPos(ctypes.byref(point))
        return point.x, point.y

    @staticmethod
    def GetPointWindow(x, y) -> int:
        class POINT(ctypes.Structure):
            _fields_ = [
                ("x", ctypes.wintypes.LONG),
                ("y", ctypes.wintypes.LONG)
            ]

        point = POINT()
        point.x = x
        point.y = y
        hwnd = user32.WindowFromPoint(point)
        if not hwnd:
            raise Exception('call GetMousePointWindow failed')
        return hwnd

    @staticmethod
    def GetWindow(hwnd, flag) -> int:
        rethwnd = None
        if flag == 0:
            rethwnd = user32.GetParent(hwnd)
        elif flag == 1:
            rethwnd = user32.GetWindow(hwnd, 5)
            # def mycallback(hwnd,extra) -> bool:
            #     nonlocal rethwnd
            #     rethwnd = hwnd
            #     return False
            # CMPFUNC = ctypes.WINFUNCTYPE(ctypes.wintypes.BOOL,ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
            # user32.EnumChildWindows(hwnd,CMPFUNC(mycallback),0)
        elif flag == 2:
            rethwnd = user32.GetWindow(hwnd, 0)
        elif flag == 3:
            rethwnd = user32.GetWindow(hwnd, 1)
        elif flag == 4:
            rethwnd = user32.GetWindow(hwnd, 2)
        elif flag == 5:
            rethwnd = user32.GetWindow(hwnd, 3)
        elif flag == 6:
            rethwnd = user32.GetWindow(hwnd, 4)
            if not rethwnd:
                rethwnd = user32.GetParent(hwnd)
            if not rethwnd:
                rethwnd = hwnd
        elif flag == 7:
            rethwnd = user32.GetTopWindow(hwnd)
            # top = hwnd
            # while True:
            #     hd = user32.GetParent(top)
            #     if not hd:
            #         rethwnd = top
            #         break
            #     top = hd
        if not rethwnd:
            return 0
        return rethwnd

    @staticmethod
    def GetWindowRect(hwnd) -> tuple:
        rect = ctypes.wintypes.RECT()
        is_ok: bool = user32.GetWindowRect(hwnd, ctypes.byref(rect))
        if not is_ok:
            raise Exception('call GetWindowRect failed')
        return (rect.left, rect.top, rect.right, rect.bottom)

    @staticmethod
    def GetWindowState(hwnd, flag) -> bool:
        if flag == 0:
            return user32.IsWindow(hwnd) == 1
        elif flag == 1:
            return Window.GetForegroundWindow() == hwnd
        elif flag == 2:
            return user32.IsWindowVisible(hwnd) == 1
        elif flag == 3:
            return user32.IsIconic(hwnd) == 1
        elif flag == 4:
            return user32.IsZoomed(hwnd) == 1
        elif flag == 5:
            GWL_EXSTYLE = -20
            WS_EX_TOPMOST = 0x00000008
            if (user32.GetWindowLongA(hwnd, GWL_EXSTYLE) & WS_EX_TOPMOST):
                return True
            else:
                return False
        elif flag == 6 or flag == 8:
            return user32.IsHungAppWindow(hwnd) == 1
        elif flag == 7:
            return user32.IsWindowEnabled(hwnd) == 1
        elif flag == 9:
            def Is64Bit() -> bool:
                class _SYSTEM_INFO(ctypes.Structure):
                    _fields_ = [
                        ("dwOemId", ctypes.wintypes.DWORD),
                        ("dwProcessorType", ctypes.wintypes.DWORD),
                        ("lpMinimumApplicationAddress", ctypes.wintypes.LPVOID),
                        ("lpMaximumApplicationAddress", ctypes.wintypes.LPVOID),
                        ("dwActiveProcessorMask", ctypes.wintypes.LPVOID),
                        ("dwNumberOfProcessors", ctypes.wintypes.DWORD),
                        ("dwProcessorType", ctypes.wintypes.DWORD),
                        ("dwAllocationGranularity", ctypes.wintypes.DWORD),
                        ("wProcessorLevel", ctypes.wintypes.WORD),
                        ("wProcessorRevision", ctypes.wintypes.WORD),
                    ]

                lpSystemInfo = _SYSTEM_INFO()
                kernel32.GetNativeSystemInfo(ctypes.byref(lpSystemInfo))
                PROCESSOR_ARCHITECTURE_IA64 = 6
                PROCESSOR_ARCHITECTURE_AMD64 = 9
                if lpSystemInfo.dwOemId in [PROCESSOR_ARCHITECTURE_IA64, PROCESSOR_ARCHITECTURE_AMD64]:
                    return True
                else:
                    return False

            if not Is64Bit():
                return False
            isWow64Process = ctypes.wintypes.BOOL(True)
            processId = Window.GetWindowProcessId(hwnd)
            PROCESS_QUERY_INFORMATION = 0x0400
            hProcess = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION, False, processId)
            if not hProcess:
                raise Exception('call GetWindowState failed:OpenProcess')
            is_ok: bool = kernel32.IsWow64Process(hProcess, ctypes.pointer(isWow64Process))
            kernel32.CloseHandle(hProcess)
            if not is_ok:
                raise Exception('call GetWindowState failed:IsWow64Process')
            if isWow64Process.value:
                return False
            return True

    @staticmethod
    def GetClientSize(hwnd) -> tuple:
        rect = ctypes.wintypes.RECT()
        is_ok: bool = user32.GetClientRect(hwnd, ctypes.byref(rect))
        if not is_ok:
            raise Exception('call GetClientRect failed')
        return (rect.right, rect.bottom)

    @staticmethod
    def ScreenToClient(hwnd, x, y) -> tuple:
        point = ctypes.wintypes.POINT()
        point.x = x
        point.y = y
        is_ok: bool = user32.ScreenToClient(hwnd, ctypes.byref(point))
        if not is_ok:
            raise Exception('call ScreenToClient failed')
        return (point.x, point.y)

    @staticmethod
    def getClientRect(hwnd) -> tuple:
        x1, y1 = Window.ClientToScreen(hwnd, 0, 0)
        x2, y2 = Window.GetClientSize(hwnd)
        x2, y2 = Window.ClientToScreen(hwnd, x2, y2)
        return (x1, y1, x2, y2)

    @staticmethod
    def MoveWindow(hwnd, x, y) -> None:
        x1, y1, x2, y2 = Window.GetWindowRect(hwnd)
        width, height = x2 - x1, y2 - y1
        is_ok: bool = user32.MoveWindow(hwnd, x, y, width, height, False)
        if not is_ok:
            raise Exception('call MoveWindow failed')

    @staticmethod
    def SetWindowSize(hwnd, width, height) -> None:
        x1, y1, x2, y2 = Window.GetWindowRect(hwnd)
        is_ok: bool = user32.MoveWindow(hwnd, x1, y1, width, height, True)
        if not is_ok:
            raise Exception('call SetWindowSize failed')

    @staticmethod
    def SetWindowText(hwnd, title):
        is_ok: bool = user32.SetWindowTextW(hwnd, title)
        if not is_ok:
            raise Exception('call SetWindowText failed')

    @staticmethod
    def SetWindowTransparent(hwnd, trans):
        is_ok: bool = user32.SetLayeredWindowAttributes(hwnd, 0, trans, 2)
        if not is_ok:
            raise Exception('call SetWindowTransparent failed')

    @staticmethod
    def SetClientSize(hwnd, width, height) -> None:
        wx1, wy1, wx2, wy2 = Window.GetWindowRect(hwnd)
        w, h = Window.GetClientSize(hwnd)
        Window.SetWindowSize(hwnd, wx2 - wx1 + width - w, wy2 - wy1 + height - h)

    @staticmethod
    def SendPaste(hwnd) -> None:
        class WINDOWPLACEMENT(ctypes.Structure):
            _fields_ = [
                ("length", ctypes.wintypes.UINT),
                ("flags", ctypes.wintypes.UINT),
                ("showCmd", ctypes.wintypes.UINT),
                ("ptMinPosition", ctypes.wintypes.POINT),
                ("ptMaxPosition", ctypes.wintypes.POINT),
                ("rcNormalPosition", ctypes.wintypes.RECT)
            ]

        if not Window.GetWindowState(hwnd, 0):
            raise Exception('call SendPaste failed:window not exist')
        wtp = WINDOWPLACEMENT()
        user32.GetWindowPlacement(hwnd, ctypes.byref(wtp))
        if (wtp.showCmd != 1):  # 没有最小化
            if wtp.showCmd == 2:  # 被最小化了
                wtp.showCmd = 9
                user32.SetWindowPlacement(hwnd, ctypes.byref(wtp))
        # 正常情况下wtp.showCmd为3，表示前台
        user32.SetForegroundWindow(hwnd)
        user32.BringWindowToTop(hwnd)
        user32.keybd_event(0x11, 0, 0x0001, 0);
        user32.keybd_event(86, 0, 0x0001, 0);
        user32.keybd_event(86, 0, 0x0001 | 0x0002, 0)
        user32.keybd_event(0x11, 0, 0x0001 | 0x0002, 0)

    @staticmethod
    def SetWindowState(hwnd, flag):
        class WINDOWPLACEMENT(ctypes.Structure):
            _fields_ = [
                ("length", ctypes.wintypes.UINT),
                ("flags", ctypes.wintypes.UINT),
                ("showCmd", ctypes.wintypes.UINT),
                ("ptMinPosition", ctypes.wintypes.POINT),
                ("ptMaxPosition", ctypes.wintypes.POINT),
                ("rcNormalPosition", ctypes.wintypes.RECT)
            ]

        is_ok = False
        if flag == 0:
            is_ok = user32.SendMessageW(hwnd, 0x0010, 0, 0)
        elif flag == 1:
            is_ok = user32.SetForegroundWindow(hwnd)
        elif flag == 2 or flag == 3:
            is_ok = user32.ShowWindow(hwnd, 2)
        elif flag == 4:
            is_ok = user32.ShowWindow(hwnd, 3)
            is_ok = user32.SetActiveWindow(hwnd)
        elif flag == 5:
            wtp = WINDOWPLACEMENT()
            is_ok = user32.GetWindowPlacement(hwnd, ctypes.byref(wtp))
            wtp.showCmd = 9
            is_ok = user32.SetWindowPlacement(hwnd, ctypes.byref(wtp))
        elif flag == 6:
            wtp = WINDOWPLACEMENT()
            is_ok = user32.GetWindowPlacement(hwnd, ctypes.byref(wtp))
            wtp.showCmd = 0
            is_ok = user32.SetWindowPlacement(hwnd, ctypes.byref(wtp))
        elif flag == 7:
            # wtp = WINDOWPLACEMENT()
            # is_ok = user32.GetWindowPlacement(hwnd, ctypes.byref(wtp))
            # wtp.showCmd = 5
            # is_ok = user32.SetWindowPlacement(hwnd, ctypes.byref(wtp))
            is_ok = user32.ShowWindow(hwnd, 9)
        elif flag == 8:
            is_ok = user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 3)
        elif flag == 9:
            is_ok = user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, 3)
        elif flag in [10, 11, 12]:
            pass
        elif flag == 13:
            pid = Window.GetWindowProcessId(hwnd)
            hProcessHandle = kernel32.OpenProcess(1, False, pid)
            is_ok = kernel32.TerminateProcess(hProcessHandle, 4)
            kernel32.CloseHandle(hProcessHandle)
        elif flag == 14:
            is_ok = user32.FlashWindow(hwnd, True)
        elif flag == 15:
            hCurWnd = user32.GetForegroundWindow()
            dwMyID = kernel32.GetCurrentThreadId()
            dwCurID = user32.GetWindowThreadProcessId(hCurWnd, 0)
            user32.AttachThreadInput(dwCurID, dwMyID, True)
            is_ok = user32.SetFocus(hwnd)
            user32.AttachThreadInput(dwCurID, dwMyID, False)
        # if not is_ok:
        #     raise Exception('窗口设置失败,请检查句柄或者参数')

    @staticmethod
    def EnumWindow(parent_, title, class_name, filter):
        """

        :param parent_:
        :param title:
        :param class_name:
        :param filter: 1,标题过滤,2,雷鸣过滤
        :return:
        """
        # 1. 枚举所有句柄
        # 定义必要的类型
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        all_windows = []

        GW_CHILD = 5
        GW_HWNDNEXT = 2

        # 遍历子窗口
        def enumerate_child_windows(hwnd):
            child_hwnd = user32.GetWindow(hwnd, GW_CHILD)
            while child_hwnd:
                all_windows.append(child_hwnd)
                # 递归枚举子窗口的子窗口
                enumerate_child_windows(child_hwnd)
                child_hwnd = user32.GetWindow(child_hwnd, GW_HWNDNEXT)

        # 顶级窗口回调函数
        def enumerate_windows(hwnd, lParam):
            # 添加顶级窗口句柄到列表
            all_windows.append(hwnd)
            # 使用递归手动枚举所有子窗口
            enumerate_child_windows(hwnd)

            return True

        # 调用 EnumWindows 枚举顶级窗口
        user32.EnumWindows(WNDENUMPROC(enumerate_windows), 0)
        # 2.过滤句柄
        hwnds = []
        for hwnd in all_windows:
            try:
                wtitle = Window.GetWindowTitle(hwnd)
                wclass = Window.GetWindowClass(hwnd)
            except:
                return True
            if filter & 1 == 1:
                if title not in wtitle:
                    continue
            if ((filter & 2) >> 1) == 1:
                if class_name.upper() not in wclass.upper():
                    continue
            if ((filter & 4) >> 2) == 1:
                try:
                    if Window.GetWindow(hwnd, 0) != parent_:
                        continue
                except:
                    continue
            if ((filter & 8) >> 3) == 1:
                if not (user32.GetParent(hwnd) == 0):
                    continue
                if kernel32.GetLastError() != 0:
                    continue
            if ((filter & 16) >> 4) == 1:
                if Window.GetWindowState(2, ) == False:
                    continue
            hwnds.append(hwnd)

        return hwnds

if __name__ == '__main__':
    hwnds = Window.EnumWindow(0,"","SunAwtCanvas",3)
    for hwnd in hwnds:
        son_hwnd = Window.GetWindow(hwnd,1)
        if not son_hwnd:
            print(hwnd)