import time

from PyQt5.QtWidgets import QWidget, QMessageBox
from ui.untitled import Ui_Form


class 主界面(QWidget, Ui_Form):
    def __init__(self):
        super(主界面, self).__init__()
        self.setupUi(self)
        self.comboBox_selece_color.addItems([
            "保留所有颜色",
            "保留黑色",
            "保留灰色",
            "保留白色",
            "保留红色1",
            "保留红色2",

            "保留橙色",
            "保留黄色",
            "保留绿色",
            "保留青色",
            "保留蓝色",

            "保留紫色"])
        self.setGeometry(1280, 720, 400, 280)  # 设置窗口的初始大小和位置
        # 设置标题
        self.setWindowTitle("dx地图优化:270207756")
    def init(self, ctrl):
        self.ctrl = ctrl

    def closeEvent(self, event):
        self.ctrl.初始化属性()
        self.ctrl.窗口显示关闭总处理_状态 = False # 关闭窗口
        self.ctrl.按键监控线程_状态 = False
        for i in range(10):
            time.sleep(0.1) # 等待窗口关闭
            if self.ctrl.窗口显示关闭总处理_状态 and self.ctrl.按键监控线程_状态:
                break
        self.ctrl.保存配置()
        event.accept()

    def 弹窗(self, 标题, 内容):
        QMessageBox.critical(self, str(标题), str(内容))
