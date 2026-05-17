# utf-8
"""
1、项目如果为中文路径，并且是用pyinstaller打包pyqt5，则需要修改如下代码
    venv/Lib/site-packages/PyInstaller/utils/hooks/qt/__init__.py
        257行，插入如下代码
            import site
            # 替换前的路径片段
            old_path_segment = '????'

            # 替换后的路径片段
            new_path_segment = '雷电中控'

            # 遍历字典并更新路径
            for key in self.location:
                if old_path_segment in self.location[key]:
                    self.location[key] = self.location[key].replace(old_path_segment, new_path_segment)
2、调试使用的时候，需要调用函数 设置中文变量
"""

from core import *

from app.home_controller import 主界面控制器

def 设置中文变量():
    # 设置cmd窗口中文编码
    cmd = " chcp 65001"
    os.system(cmd)
    # 设置QT窗口中文变量(调试使用,如打包把该项目移植到英文路径并注释这段代码，或者是用我提供好的PyQt5覆盖)
    qt_path = os.path.join(os.getcwd(), "venv", "Lib", "site-packages", "PyQt5", "Qt5", "plugins", "platforms")
    if os.path.exists(qt_path):
        os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = qt_path
    else:
        print(f"警告：未找到指定的 Qt 插件路径：{qt_path}")
# C:/Users/Administrator/AppData/Local/pyinstaller/bincache01py3864bit/dxGame/dx_lib/x64/
# 按装订区域中的绿色按钮以运行脚本。
if __name__ == '__main__':

    设置中文变量()
    app = QApplication(sys.argv)
    控制器 = 主界面控制器()
    控制器.主界面.init(控制器)
    sys.exit(app.exec_())


