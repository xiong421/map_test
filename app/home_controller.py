# -*- coding: UTF-8 -*-
import math
import os
import threading
import time

from core import *
from dxGame import td_info, gl_info
from dxGame.dx_a_start import 直线优化路径, 补充直线, 取直线的最远一个坐标, 生成骨干网, cv设置洪水填充, 地图拼接, 生成探索路径
from dxGame.dx_km_class import DXKM
from app.save_controller import PYQT存档控制器
from app.view import  主界面
from 公共变量 import *
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QTableWidgetItem, QFileDialog
from PyQt5.QtWidgets import QApplication
import cv2
import numpy as np
from dxGame import *
from functools import wraps
def catch_exception(func):
    @wraps(func)  # 保留原函数元信息
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            args[0].显示日志(f"🚨 函数 {func.__name__} 异常: {type(e).__name__} - {e}")
    return wrapper


class 主界面控制器:
    # 初始化
    def __init__(self):
        self.初始化属性()
        self.x = -1
        self.y = -1
        self.mouse_x = -1  # 鼠标点击的x坐标
        self.mouse_y = -1  # 鼠标点击的y坐标
        self.开始寻路_实时路线 = []
        self.按键_状态 = False
        # 初始化界面和显示界面
        self.主界面 = 主界面()
        self.主界面.show()  # 显示界面
        # 加载配置
        self.save = PYQT存档控制器(HOME_CONFIG, self.主界面)
        self.载入配置()
        # 加载事件
        self.bind_event()

        # 初始化插件
        self.dx = DX()

        self.窗口显示关闭总处理()
        self.按键监控()

    def 初始化属性(self):

        # 初始化属性
        self.image_test = None
        self.图片_调色图 = None
        self.图片_本地图 = None
        self.图片_寻路 = None
        self.图片_截图 = None
        self.图片_截图_二值 = None
        self.图片_寻路_二值 = None
        self.图片_缩放后 = None

        self.显示寻路_状态 = None
        self.循环截图_状态 = None
        self.上次地图二值化参数 = None
        self.洪水填充_状态 = None

        self.图片_寻路测试_地图 = None
        self.图片_寻路测试_地图_状态 = None
        self.图片_寻路测试_地图_绘制路线 = None

        self.图片_地图拼接 = None
        self.图片_地图拼接_状态 = None
        self.图片_地图拼接_绘制路线 = None


        self.窗口显示关闭总处理_状态 = True
        self.按键监控线程_状态 = True

    def 显示日志(self, text):
        # 检测text长度，如果超过20，则显示截取前20个字符
        if len(text) > 40:
            text = text[:40] + "..."
        self.主界面.label_log.setText(text)
        print(text)

    def 载入配置(self):
        self.save.更新缓存到界面()

    def 保存配置(self):
        self.save.保存()

    def bind_event(self):
        self.主界面.pushButton_dakaiwenjianjia.clicked.connect(lambda: self.打开文件夹())
        self.主界面.pushButton_jietuceshi.clicked.connect(lambda: self.截图测试())
        self.主界面.pushButton_dianjiceshi.clicked.connect(lambda: self.点击测试())
        # 设置载入事件
        self.主界面.pushButton_dakai.clicked.connect(lambda: self.打开())
        self.主界面.pushButton_benditu_zairu.clicked.connect(lambda: self.载入本地图片())
        self.主界面.pushButton_xianshibenditu.clicked.connect(lambda: self.显示本地图())

        self.主界面.pushButton_zhuaqujubing.pressed.connect(lambda: self.抓取句柄())  # 按下抓取句柄

        self.主界面.pushButton_jietuyici.clicked.connect(lambda: self.截图一次())
        self.主界面.pushButton_kaishixunhuanjietu.clicked.connect(lambda: self.循环截图())
        self.主界面.pushButton_jietu_baocuntupian.clicked.connect(lambda: self.截图_保存图片())
        self.主界面.pushButton_xianshijietu.clicked.connect(lambda: self.显示截图())

        self.主界面.pushButton_jisuansuofang.clicked.connect(lambda: self.计算缩放())
        self.主界面.pushButton_baocunsuofanghoutupian.clicked.connect(lambda: self.保存缩放后图片())

        self.主界面.pushButton_jiluzuobiaoyuerzhihuacanshu.clicked.connect(lambda: self.记录坐标与二值化参数())
        self.主界面.pushButton_xunlu.clicked.connect(lambda: self.显示寻路())

        # 设置调色事件
        self.主界面.pushButton_tiaose_zairu.clicked.connect(lambda: self.调色_载入())
        self.主界面.pushButton_bendi_baocuntupian.clicked.connect(lambda: self.本地调色后_保存图片())
        # hsv
        self.主界面.pushButton_xianshitiaosetu.clicked.connect(lambda: self.显示调色图())
        self.主界面.comboBox_selece_color.currentIndexChanged.connect(
            lambda index: self.下拉设置hsv颜色(index))  # 下拉框事件
        self.主界面.horizontalSlider_1_h_min.valueChanged.connect(lambda value: self.滑动())
        self.主界面.horizontalSlider_2_s_min.valueChanged.connect(lambda value: self.滑动())
        self.主界面.horizontalSlider_3_v_min.valueChanged.connect(lambda value: self.滑动())
        self.主界面.horizontalSlider_4_h_max.valueChanged.connect(lambda value: self.滑动())
        self.主界面.horizontalSlider_5_s_max.valueChanged.connect(lambda value: self.滑动())
        self.主界面.horizontalSlider_6_v_max.valueChanged.connect(lambda value: self.滑动())
        self.主界面.pushButton_hsv_queding.clicked.connect(lambda: self.hsv_确定())
        # 二值化
        self.主界面.horizontalSlider_erzhihua_min.valueChanged.connect(lambda value: self.滑动())
        self.主界面.horizontalSlider_erzhihua_max.valueChanged.connect(lambda value: self.滑动())
        self.主界面.pushButton_erzhihua_queding.clicked.connect(lambda: self.二值化_确定())

        # 拓展黑边
        self.主界面.checkBox_tiaose_zengjiaheibian.clicked.connect(lambda: self.调色())  # 添加黑边
        # 膨胀和腐蚀
        self.主界面.checkBox_tiaose_xianpengzhangzaifushi.clicked.connect(lambda: self.调色())  # 先膨胀在腐蚀or先腐蚀在膨胀
        self.主界面.checkBox_tiaose_fushi.clicked.connect(lambda: self.调色())  # 腐蚀
        self.主界面.horizontalSlider_tiaose_fushi.valueChanged.connect(lambda: self.调色())  # 腐蚀滑动
        self.主界面.checkBox_tiaose_pengzhang.clicked.connect(lambda: self.调色())  # 膨胀
        self.主界面.horizontalSlider_tiaose_pengzhang.valueChanged.connect(lambda: self.调色())  # 膨胀滑动
        # 洪水填充
        self.主界面.checkBox_hongshuitianchogndonghua.clicked.connect(lambda: self.调色())
        self.主界面.pushButton_tiaose_tingzhihongshuidonghua.clicked.connect(lambda: self.停止洪水填充())
        self.主界面.pushButton_tiaose_hongshui_huoquqishiweizhi1.clicked.connect(lambda: self.获取洪水填充起始点(1))
        self.主界面.pushButton_tiaose_hongshui_huoquqishiweizhi2.clicked.connect(lambda: self.获取洪水填充起始点(2))
        self.主界面.pushButton_tiaose_hongshui_huoquqishiweizhi3.clicked.connect(lambda: self.获取洪水填充起始点(3))
        self.主界面.pushButton_tiaose_hongshui_huoquqishiweizhi4.clicked.connect(lambda: self.获取洪水填充起始点(4))

        # 地图优化
        self.主界面.pushButton_map_dakai.clicked.connect(lambda: self.打开_地图优化())
        self.主界面.pushButton_map_zairu.clicked.connect(lambda: self.地图优化_载入())

        # 寻路测试
        self.主界面.pushButton_xl_dakaiguihuaditu.clicked.connect(lambda: self.寻路测试_打开规划地图())
        self.主界面.pushButton_xl_zairuditu.clicked.connect(lambda: self.地图优化_载入地图())

        self.主界面.pushButton_xl_dakailianxulujing.clicked.connect(lambda: self.寻路测试_打开连续路径())
        self.主界面.pushButton_xl_zairulujing.clicked.connect(lambda: self.地图优化_载入路径())

        self.主界面.pushButton_xl_huoquqishizuobiao.clicked.connect(lambda: self.寻路测试_获取起点坐标())
        self.主界面.pushButton_xl_huoquzhongdianzuobiao.clicked.connect(lambda: self.寻路测试_获取终点坐标())
        self.主界面.pushButton_xl_shengchengxunluguihua.clicked.connect(lambda: self.寻路测试_生成路径规划())

        self.主界面.pushButton_xl_zhuazhognxinzuobiao.pressed.connect(lambda: self.寻路测试_抓中心坐标())
        self.主界面.pushButton_xl_kaishixunlu.clicked.connect(lambda: self.寻路测试_开始寻路())

        self.主界面.pushButton_xl_tianjiazuobiao.clicked.connect(lambda: self.寻路测试_添加坐标())
        self.主界面.pushButton_xl_qingkongzuobiao.clicked.connect(lambda: self.寻路测试_清空坐标())

        self.主界面.pushButton_xl_baocundaolianxulujing.clicked.connect(lambda: self.寻路测试_保存到连续路径())
        self.主界面.pushButton_xl_youhualujinig.clicked.connect(lambda: self.寻路测试_优化路径())
        self.主界面.pushButton_xl_huizhiluxian.clicked.connect(lambda: self.寻路测试_绘制路线())
        self.主界面.pushButton_xl_xianshiditu.clicked.connect(lambda: self.寻路测试_显示地图())

        # 地图拼接
        self.主界面.pushButton_pj_kaishijilu.clicked.connect(lambda: self.地图拼接_开始记录())
        self.主界面.pushButton_pj_xianshiditu.clicked.connect(lambda: self.地图拼接_显示地图())
        self.主界面.pushButton_pj_baocunditu.clicked.connect(lambda: self.地图拼接_保存地图())
        self.主界面.pushButton_pj_zhuazhongxin.clicked.connect(lambda: self.地图拼接_抓中心())
        self.主界面.pushButton_pj_tansuoxunlu.clicked.connect(lambda: self.地图拼接_探索寻路())
        self.主界面.pushButton_pj_shengchengtansuolujing.clicked.connect(lambda: self.地图拼接_生成探索路径())
        self.主界面.pushButton_pj_xianshihuizhi.clicked.connect(lambda: self.地图拼接_显示绘制())

    @catch_exception
    def 打开文件夹(self):
        os.startfile(图片目录)

    @catch_exception
    def 设置截图键鼠模式(self):
        hwnd = self.主界面.lineEdit_jubing.text()
        if not hwnd:
            self.显示日志("请先输入句柄")
            return
        try:
            hwnd = int(hwnd)
        except Exception as e:
            self.显示日志("句柄非整数")
            return
        if not self.dx.GetWindowState(hwnd, 0):
            self.显示日志("句柄不存在")
            return
        screen_mode = self.主界面.comboBox_screen_mode.currentText()
        km_mode = self.主界面.comboBox_km_mode.currentText()
        s_dct = {
            "dxgi截图前台":lambda:DXGI(hwnd),
            "gdi后台":lambda:Display_gdi(hwnd=hwnd,mode=0),
            "gdi前台":lambda:Display_gdi(hwnd=hwnd,mode=1),
        }
        km_dct = {
            "驱动键鼠前台":lambda:DXKM(hwnd),
            "消息键鼠后台":lambda:KM_windows(hwnd),
            "模拟键鼠前台":lambda:KMSI(hwnd),
        }
        try:
            self.dx.screenshot = s_dct.get(screen_mode)()
        except Exception as e:
            self.显示日志(f"截图模式设置失败:{e}")
            return False
        try:
            self.dx.KM = km_dct.get(km_mode)()
            self.dx.KM.set_delay(0.05, 0.05)
        except Exception as e:
            self.显示日志(f"键鼠模式设置失败:{e}")
            return False
        return True
    @catch_exception
    def 截图测试(self):
        if not self.设置截图键鼠模式():
            return
        name = self.主界面.pushButton_jietuceshi.text()
        if name == "截图测试":
            image = self.dx.Capture()
            self.image_test = np.array(image.get_memoryview())
            self.主界面.pushButton_jietuceshi.setText("关闭截图")
        else:
            self.image_test = None
            self.主界面.pushButton_jietuceshi.setText("截图测试")

    @catch_exception
    def 点击测试(self):
        if not self.设置截图键鼠模式():
            return
        try:
            loc = self.主界面.lineEdit_dianjiceshi.text()
            loc = eval(loc)
            self.dx.MoveTo(*loc)
            self.dx.LeftClick()
            self.显示日志("点击成功")
        except Exception as e:
            self.显示日志(f"点击失败:{e}")
            return False

    @catch_exception
    def 打开(self):
        # pyqt5弹出文件选择框
        temp = self.主界面.lineEdit_bendidaditutupian.text()
        if temp:
            path_dir = temp
        else:
            path_dir = 图片目录
        file_path, _ = QFileDialog.getOpenFileName(None, "选择文件", path_dir, "Image Files (*.bmp *.png)")
        if not os.path.exists(file_path):
            self.显示日志("图片路径不存在")
            return False
        self.主界面.lineEdit_bendidaditutupian.setText(file_path)
        self.图片_本地图 = CV(path=file_path).img
        self.显示日志(f"已载入 {file_path}")
        return True

    @catch_exception
    def 本地调色后_保存图片(self):
        if self.图片_调色图 is None:
            self.显示日志("无本地调色图,请先导入图片,并设置调色参数")
            return
        time_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        file_name = 图片目录 + "/" + f"本地调色_{time_str}.bmp"
        CV(img=self.图片_调色图).保存图像(file_name)

        self.显示日志(f"保存:{file_name}")

    @catch_exception
    def 截图一次(self, print_log=True,init=True):
        if init:
            if not self.设置截图键鼠模式():
                return

        center_loc = self.主界面.lineEdit_leidazhognxin.text()
        r = self.主界面.lineEdit_banjing.text()
        if not center_loc or not r:
            self.显示日志("请先输入小地图雷达中心,半径")
            return
        try:
            r = int(r)
            x_loc, y_loc = center_loc.split(",")
            x_loc, y_loc = int(x_loc), int(y_loc)
            x1, y1, x2, y2 = x_loc - r, y_loc - r, x_loc + r, y_loc + r
        except Exception as e:
            self.显示日志("小地图雷达中心,半径 格式不对")
            return

        try:
            image = self.dx.Capture(x1, y1, x2, y2)
            if image.shape[0] == 0 or image.shape[1] == 0:
                self.显示日志("坐标越界")
                return
            self.图片_截图 = np.array(image.get_memoryview())
            if self.主界面.checkBox_jietu_erzhihua.isChecked():
                self.主界面.checkBox_erzhihua.setChecked(True)
                try:
                    self.图片_截图_二值 = self.指定图片调色(self.图片_截图)
                except Exception as e:
                    上次错误日志 = self.主界面.label_log.text()
                    self.显示日志(f"截图二值化异常:{e}")
                    return
            else:
                self.图片_截图_二值 = None

            if print_log:
                self.显示日志("截图成功")
            if self.主界面.checkBox_zr_zidongbaocunbendi.isChecked():
                self.保存图片(self.图片_截图, "截图")
            if self.主界面.checkBox_zr_zidongbaocunerzhihuatudaobendi.isChecked():
                self.保存图片(self.图片_截图_二值, "截图_二值化")



            return True
        except Exception as e:
            self.显示日志(f"截图失败 {e}")
            return

    @catch_exception
    def 循环截图(self):
        name = self.主界面.pushButton_kaishixunhuanjietu.text()
        if name == "循环截图":
            def func():
                self.主界面.pushButton_kaishixunhuanjietu.setText("停止循环截图")
                self.循环截图_状态 = True
                if self.设置截图键鼠模式():
                    while self.循环截图_状态:
                        flag = self.截图一次(print_log=False,init=False)
                        if not flag:
                            break
                        delay = self.主界面.lineEdit_zr_jieitujiange.text()
                        if delay:
                            try:
                                time.sleep(float(delay))
                            except Exception as e:
                                pass
                self.主界面.pushButton_kaishixunhuanjietu.setText("循环截图")

            threading.Thread(target=func, daemon=True).start()
        elif name == "停止循环截图":
            self.循环截图_状态 = False

    @catch_exception
    def 保存图片(self, img, name):
        if img is None:
            self.显示日志("请先截图")
            return
        # 年月日时分秒毫秒
        time_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        file_name = 图片目录 + "/" + f"{name}_{time_str}.bmp"
        CV(img=img).保存图像(file_name)
        self.显示日志(f"保存:{file_name}")

    @catch_exception
    def 截图_保存图片(self):
        self.保存图片(self.图片_截图, "截图")

    @catch_exception
    def 计算缩放(self):
        if self.图片_截图 is None:
            self.显示日志("请先截图")
            return
        if self.图片_本地图 is None:
            self.显示日志("请先导入本地图")
            return
        if self.图片_截图_二值 is None:
            self.显示日志("请先截图二值化")
            return
        if len(self.图片_截图_二值.shape) > 2:
            temp_iamge = cv2.cvtColor(self.图片_截图_二值, cv2.COLOR_BGR2GRAY)
        else:
            temp_iamge = self.图片_截图_二值
        if len(self.图片_本地图.shape) > 2:
            image_gray = cv2.cvtColor(self.图片_本地图, cv2.COLOR_BGR2GRAY)
        else:
            image_gray = self.图片_本地图
        max_num2 = 0
        max_df = 0
        for i in range(1, 10):
            df = 0.5 + (i * 0.1)
            s = time.time()
            image = cv2.resize(src=image_gray, dsize=None, fx=df, fy=df)

            np_image = image

            # 模板匹配
            result = cv2.matchTemplate(np_image, temp_iamge, 5)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            yloc, xloc = np.where(result >= 0.2)
            if len(xloc):
                max_num = max_val
                if max_num > max_num2:
                    max_num2 = max_num
                    max_df = df
            # endregion
        if max_df:
            self.主界面.lineEdit_suofangxishu.setText(f"{max_df:.1f}")
            self.显示日志(f"计算缩放成功:{max_df:.1f}")
            return
        self.显示日志("计算缩放失败")
        return

    @catch_exception
    def 保存缩放后图片(self):
        if self.图片_本地图 is None:
            self.显示日志("请先载入本地图")
            return
        try:
            df = float(self.主界面.lineEdit_suofangxishu.text())
        except Exception as e:
            self.显示日志("请先设置好 缩放倍数")
            return
        self.图片_缩放后 = cv2.resize(src=self.图片_本地图, dsize=None, fx=df, fy=df)
        time_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        file_name = 图片目录 + "/" + f"缩放后_{time_str}.bmp"
        CV(img=self.图片_缩放后).保存图像(file_name)
        self.显示日志(f"保存:{file_name}")

    @catch_exception
    def 显示调色图(self):
        if self.图片_调色图 is None:
            self.显示日志("请先载入调色图")
            return
        name = self.主界面.pushButton_xianshitiaosetu.text()
        if name == "显示调色图":
            self.主界面.pushButton_xianshitiaosetu.setText("关闭调色图")
        elif name == "关闭调色图":
            self.主界面.pushButton_xianshitiaosetu.setText("显示调色图")

    @catch_exception
    def 载入本地图片(self):
        try:
            # 导入本地图片
            path = self.主界面.lineEdit_bendidaditutupian.text()
            if os.path.exists(path):
                self.图片_本地图 = CV(path=path).img
                self.显示日志("载入成功")
                return True
            if self.图片_本地图 is None:
                self.显示日志("本地图片未导入")
                return
        except Exception as e:
            self.显示日志(f"本地图片导入异常:{e}")
            return

    @catch_exception
    def 显示本地图(self):
        name = self.主界面.pushButton_xianshibenditu.text()
        if name == "显示本地图":
            self.主界面.pushButton_xianshibenditu.setText("关闭本地图")
        else:
            self.主界面.pushButton_xianshibenditu.setText("显示本地图")

    @catch_exception
    def 显示寻路(self):
        def 获取地图二值化参数(map_line, x, y, 是否找到图):

            if 是否找到图:
                if self.上次地图二值化参数:
                    return self.上次地图二值化参数
                else:
                    if x == -1:
                        self.上次地图二值化参数 = map_line[0][2:]
                    else:
                        r = int(self.主界面.lineEdit_banjing.text()) // 3
                        for x1, y1, h1, s1, v1, h2, s2, v2, t_min, t_max in map_line:
                            if x1 - r <= x <= x + r and y1 - r <= y <= y1 + r:
                                self.上次地图二值化参数 = h1, s1, v1, h2, s2, v2, t_min, t_max
                                break
                        else:
                            self.上次地图二值化参数 = map_line[0][2:]
                    return self.上次地图二值化参数
            else:
                if x == -1:
                    self.上次地图二值化参数 = map_line[0][2:]
                else:
                    r = int(self.主界面.lineEdit_banjing.text()) // 4
                    for x1, y1, h1, s1, v1, h2, s2, v2, t_min, t_max in map_line:
                        if x1 - r <= x <= x + r and y1 - r <= y <= y1 + r:
                            self.上次地图二值化参数 = h1, s1, v1, h2, s2, v2, t_min, t_max
                            break
                    else:
                        self.上次地图二值化参数 = map_line[0][2:]
                return self.上次地图二值化参数

        # 前置判断
        if self.图片_本地图 is None:
            self.显示日志("请先载入本地图")
            return
        if self.图片_截图 is None:
            self.显示日志("请先截图")
            return
        if self.主界面.checkBox_qiyongdituyouhua.isChecked():
            map_text = self.主界面.textBrowser_map_text.toPlainText()
            if not map_text:
                self.显示日志("请先载入地图二值化参数,在勾选")
                return
            try:
                map_line = []
                for line in map_text.split("\n"):
                    if not line:
                        continue
                    line = eval(line)
                    map_line.append(line)
            except Exception as e:
                self.显示日志(f"地图优化路径文本异常 {e}")
                return
        else:
            map_line = None
        sim = self.主界面.lineEdit_xiangsidu.text()
        try:
            sim = float(sim)
        except Exception as e:
            self.显示日志("相似度必须为浮点数")
            return

        name = self.主界面.pushButton_xunlu.text()
        if name == "显示寻路":
            def func():
                """
                初始化相关窗口,图片，大小

                2.寻路

                    找到位置，绘制
                        勾选锁定,则设置范围
                    未找到位置
                        使用优化地图参数在找一次
                """
                self.显示寻路_状态 = True
                self.主界面.pushButton_xunlu.setText("关闭寻路")
                H, W = self.图片_本地图.shape[:2]
                r = self.图片_截图.shape[0]  # 直径
                # region opencv
                # 保证np_old_image为三通道,方便绘图红框
                np_old_image = self.图片_本地图
                if len(np_old_image.shape) == 2:
                    np_old_image = cv2.cvtColor(np_old_image, cv2.COLOR_GRAY2BGR)
                np_gray_image = cv2.cvtColor(np_old_image, cv2.COLOR_BGR2GRAY)
                x1, y1, x2, y2 = 0, 0, W, H

                while self.显示寻路_状态:
                    # 启动优化 当 找不到图时, 使用优化地图参数
                    if self.主界面.checkBox_qiyongdituyouhua.isChecked():
                        if map_line is None:
                            self.显示日志("请先勾选:启动优化，在打开寻路")
                            self.显示寻路_状态 = False
                            continue
                        auto, hsv_flag, _x, _y, h1, s1, v1, h2, s2, v2, t_flag, t_min, t_max = map_line[0]
                        原图 = self.图片_截图
                        原图 = self.自动识别(auto, 原图)
                        原图 = self.设置hsv(hsv_flag, 原图, h1, s1, v1, h2, s2, v2)
                        原图 = self.设置二值化(t_flag, 原图, t_min, t_max)
                        #
                        # templ_hsv_image = cv2.cvtColor(self.图片_截图, cv2.COLOR_BGR2HSV)
                        # mask = cv2.inRange(templ_hsv_image, (h1, s1, v1), (h2, s2, v2))
                        # templ_image = cv2.bitwise_and(self.图片_截图, self.图片_截图, mask=mask)
                        # templ_gray = cv2.cvtColor(templ_image, cv2.COLOR_BGR2GRAY)
                        # templ = cv2.inRange(templ_gray, t_min, t_max)
                        np_templ = 原图
                    else:
                        self.主界面.checkBox_erzhihua.setChecked(True)
                        np_templ = self.指定图片调色(self.图片_截图)
                        h1, s1, v1, h2, s2, v2, t_min, t_max = self.获取调色参数()[:8]
                        self.显示日志(f"{h1, s1, v1, h2, s2, v2, t_min, t_max}")

                    np_image = copy.deepcopy(np_gray_image)
                    if y2 <= y1 or x2 <= x1:
                        self.显示日志("范围异常")
                        break
                    if y2 - y1 < np_templ.shape[0] or x2 - x1 < np_templ.shape[1]:
                        x1, y1, x2, y2 = 0, 0, W, H
                    result = cv2.matchTemplate(np_image[y1:y2, x1:x2], np_templ, 5)
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    yloc, xloc = np.where(result >= sim)
                    是否找到图 = len(xloc)
                    if 是否找到图:  # 绘制红色方框，左上角绘制坐标和相似度,中心画一个红点粗细点
                        x, y = max_loc[0] + x1, max_loc[1] + y1  # 左上坐标
                        self.x, self.y = x + r // 2, y + r // 2  # 中心坐标
                        if self.主界面.checkBox_suodingxunlu.isChecked():
                            r2 = 10 + r // 2
                            x1, y1, x2, y2 = self.x - r2, self.y - r2, self.x + r2, self.y + r2
                            x1 = max(x1, 0)
                            y1 = max(y1, 0)
                            x2 = min(x2, W)
                            y2 = min(y2, H)
                        np_show_image = copy.deepcopy(np_old_image)

                        cv2.rectangle(np_show_image, (x, y), (x + r, y + r), (0, 0, 255), 2)
                        cv2.putText(np_show_image, f"x={self.x},y={self.y},sim={max_val:.2f}", (15, 15),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
                        if self.主界面.checkBox_suodingxunlu.isChecked():
                            cv2.rectangle(np_show_image, (x1, y1), (x2, y2), (255, 0, 0), 1)
                        cv2.circle(np_show_image, (x + r // 2, y + r // 2), 2, (0, 0, 255), 2)
                        lst = copy.deepcopy(self.开始寻路_实时路线)
                        if lst:
                            # 绘制连续线段
                            for i in range(len(lst) - 1):
                                cv2.line(np_show_image, lst[i], lst[i + 1], (0, 0, 255), 2)
                        self.图片_寻路 = np_show_image
                    else:
                        self.图片_寻路 = np_old_image
                        x1, y1, x2, y2 = 0, 0, W, H
                    if not self.主界面.checkBox_suodingxunlu.isChecked():
                        x1, y1, x2, y2 = 0, 0, W, H
                    if self.主界面.checkBox_xunlu_erzhihua.isChecked():
                        self.图片_寻路_二值 = np_templ
                    else:
                        self.图片_寻路_二值 = None
                        # endregion
                self.主界面.pushButton_xunlu.setText("显示寻路")

            threading.Thread(target=func, daemon=True).start()
            return True
        elif name == "关闭寻路":
            self.显示寻路_状态 = False

    @catch_exception
    def 显示截图(self):
        name = self.主界面.pushButton_xianshijietu.text()
        if name == "显示截图":
            self.主界面.pushButton_xianshijietu.setText("关闭截图")
        elif name == "关闭截图":
            self.主界面.pushButton_xianshijietu.setText("显示截图")

    @catch_exception
    def hsv_确定(self):
        value = self.主界面.lineEdit_rgb_hsv.text()
        try:
            value = [int(i) for i in value.split(",")]
        except Exception as e:
            self.显示日志("请填写6个整数,逗号隔开")
            return
        if len(value) != 6:
            self.显示日志("请填写6个整数,逗号隔开")
            return

        h1, s1, v1, h2, s2, v2 = value
        if not (
                0 <= h1 <= 179 and 0 <= h2 <= 179 and 0 <= s1 <= 255 and 0 <= s2 <= 255 and 0 <= v1 <= 255 and 0 <= v2 <= 255):
            self.显示日志("hsv颜色范围不对,h(0-179),s(0-255),v(0-255)")
            return
        # 分别设置rgb最小值和最大值的滑动数值
        self.主界面.horizontalSlider_1_h_min.setValue(h1)
        self.主界面.horizontalSlider_2_s_min.setValue(s1)
        self.主界面.horizontalSlider_3_v_min.setValue(v1)
        self.主界面.horizontalSlider_4_h_max.setValue(h2)
        self.主界面.horizontalSlider_5_s_max.setValue(s2)
        self.主界面.horizontalSlider_6_v_max.setValue(v2)

    @catch_exception
    def 二值化_确定(self):
        text = self.主界面.lineEdit_erzhihua.text()
        value = [int(i) for i in text.split(",")]
        self.主界面.horizontalSlider_erzhihua_min.setValue(value[0])
        self.主界面.horizontalSlider_erzhihua_max.setValue(value[1])

    @catch_exception
    def 下拉设置hsv颜色(self, index):
        name = self.主界面.comboBox_selece_color.currentText()
        value = getattr(HSV_COLOR, name, None)
        if not value:
            self.显示日志(f"没有这个颜色 {name}")
            return
        h1, s1, v1 = value[0]
        h2, s2, v2 = value[1]
        # 分别设置rgb最小值和最大值的滑动数值
        self.主界面.horizontalSlider_1_h_min.setValue(h1)
        self.主界面.horizontalSlider_2_s_min.setValue(s1)
        self.主界面.horizontalSlider_3_v_min.setValue(v1)
        self.主界面.horizontalSlider_4_h_max.setValue(h2)
        self.主界面.horizontalSlider_5_s_max.setValue(s2)
        self.主界面.horizontalSlider_6_v_max.setValue(v2)

    @catch_exception
    def 滑动(self, *args, **kwargs):
        self.调色()
        h1, s1, v1, h2, s2, v2, t_min, t_max, back_data, fs_value, pz_value, hs_locs, hs_v = self.获取调色参数()
        self.主界面.lineEdit_rgb_hsv.setText(f"{h1},{s1},{v1},{h2},{s2},{v2}")
        self.主界面.lineEdit_erzhihua.setText(f"{t_min},{t_max}")

    @catch_exception
    def 调色(self, *args, **kwargs):

        原图 = self.设置本地图or截图()
        原图 = self.指定图片调色(原图)
        self.图片_调色图 = 原图

    @catch_exception
    def 设置本地图or截图(self):
        if self.主界面.checkBox_tiaose_jietu.isChecked():
            原图 = self.图片_截图
        else:
            原图 = self.图片_本地图
        if 原图 is None:
            self.显示日志("请先导入本地图or截图,再调色")
            return
        return 原图

    @catch_exception
    def 指定图片调色(self, 原图):
        h1, s1, v1, h2, s2, v2, t_min, t_max, back_data, fs_value, pz_value, hs_locs, hs_v = self.获取调色参数()
        原图 = self.自动识别(self.主界面.checkBox_ts_zidongshibie.isChecked(), 原图)
        原图 = self.设置hsv(self.主界面.checkBox_zhezhao.isChecked(), 原图, h1, s1, v1, h2, s2, v2)
        原图 = self.设置二值化(self.主界面.checkBox_erzhihua.isChecked(), 原图, t_min, t_max)
        原图 = self.填充裁剪黑边(原图, back_data)
        原图 = self.洪水填充(原图, hs_locs, hs_v)
        原图 = self.设置腐蚀膨胀(原图, fs_value, pz_value)
        return 原图

    @catch_exception
    def 自动识别(self, auto, 原图):
        """
        自动提取提取白灰色道路
        :return:
        """

        if not auto:
            return 原图
        if 原图 is None:
            return
        if len(原图.shape) < 3:
            return 原图
        yuv = cv2.cvtColor(原图, cv2.COLOR_BGR2YUV)
        y, u, v = cv2.split(yuv)

        # 顶帽运算增强白灰色道路
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        tophat = cv2.morphologyEx(y, cv2.MORPH_TOPHAT, kernel)

        # 自适应颜色阈值
        mask = cv2.inRange(yuv, (180, 120, 120), (255, 140, 140))

        # 边缘检测与区域生长
        edges = cv2.Canny(tophat, 30, 90)

        mask = CV(img=mask).膨胀(3, 3).img  # 这里是因为有些噪点，所以先膨胀，在和下面的edges操作，去除edges的噪声
        # 显式条件判断逻辑
        mask = np.where(
            edges == 255,  # 当edges为白时
            np.where(mask == 255, 0, 255),  # mask白则黑，否则白
            0  # edges为黑时输出黑
        ).astype(np.uint8)
        # 膨胀
        mask = CV(img=mask).膨胀(4, 4).img
        # 和原图进行逻辑或运算
        new_img = cv2.bitwise_or(原图, 原图, mask=mask)
        return new_img

    @catch_exception
    def 设置hsv(self, hsv_flag, 原图, h1, s1, v1, h2, s2, v2):
        if 原图 is None:
            return
        if hsv_flag:
            if len(原图.shape) > 2:
                hsv_image = cv2.cvtColor(原图, cv2.COLOR_BGR2HSV)
                mask = cv2.inRange(hsv_image, (h1, s1, v1), (h2, s2, v2))
                原图 = cv2.bitwise_and(原图, 原图, mask=mask)
        return 原图

    @catch_exception
    def 设置二值化(self, t_flag, 原图, t_min, t_max):
        if 原图 is None:
            return
        if t_flag:
            if len(原图.shape) > 2:
                原图 = cv2.cvtColor(原图, cv2.COLOR_BGR2GRAY)
            原图 = cv2.inRange(原图, t_min, t_max)
        return 原图

    @catch_exception
    def 填充裁剪黑边(self, 原图, back_data):
        if 原图 is None:
            return
        if self.主界面.checkBox_tiaose_zengjiaheibian.isChecked():
            if len(原图.shape) == 3:
                self.显示日志("请转成二值化")
                return
            try:
                上下左右 = [int(x) for x in back_data.split(",")]
                上, 下, 左, 右 = 上下左右
            except Exception as e:
                self.显示日志(f"黑边填写错误:{e}")
                return
            # 计算需填充的边距
            add_top = 上
            add_bottom = 下
            add_left = 左
            add_right = 右

            # 扩展黑边
            原图 = cv2.copyMakeBorder(
                原图, add_top, add_bottom, add_left, add_right,
                cv2.BORDER_CONSTANT, value=0
            )
            return 原图
        return 原图

    @catch_exception
    def 设置腐蚀膨胀(self, 原图, fs_value, pz_value):
        if not self.主界面.checkBox_tiaose_fushi.isChecked() and not self.主界面.checkBox_tiaose_pengzhang.isChecked():
            return 原图
        if 原图 is None:
            return
        if len(原图.shape) > 2:
            self.显示日志("请先二值化,在腐蚀膨胀")
            return

        def 腐蚀(原图, fs_value):
            fs_value = int(fs_value)
            if self.主界面.checkBox_tiaose_fushi.isChecked() and fs_value > 0:
                原图 = CV(img=原图).腐蚀(fs_value, fs_value).img
            return 原图

        def 膨胀(原图, pz_value):
            pz_value = int(pz_value)
            if self.主界面.checkBox_tiaose_pengzhang.isChecked() and pz_value > 0:
                原图 = CV(img=原图).膨胀(pz_value, pz_value).img
            return 原图

        if self.主界面.checkBox_tiaose_xianpengzhangzaifushi.isChecked():
            原图 = 膨胀(原图, pz_value)
            原图 = 腐蚀(原图, fs_value)

        else:
            原图 = 腐蚀(原图, fs_value)
            原图 = 膨胀(原图, pz_value)
        self.主界面.checkBox_tiaose_fushi.setText(f"腐蚀({fs_value})")
        self.主界面.checkBox_tiaose_pengzhang.setText(f"膨胀({pz_value})")
        return 原图

    @catch_exception
    def 洪水填充(self, 原图, hs_locs, hs_v):
        def cv设置洪水动画(img, seed_point_list, fill_color, loDiff=5, connectivity=4, step=10):
            # 把img的白色墙壁改成改成30,避免跟连通域粘连
            img[img == 255] = 30
            for seed_point in seed_point_list:
                if not seed_point:
                    continue
                seed_point = [int(x) for x in seed_point.split(",")]
                h, w = img.shape[:2]
                if seed_point[1] >= h or seed_point[0] >= w:
                    self.显示日志("坐标越界")
                    return img

                stack = [seed_point]
                visited = np.zeros((h, w), dtype=np.uint8)
                original_color = img[seed_point[1], seed_point[0]]  # [y, x]‌:ml-citation{ref="3,4" data="citationList"}
                # 定义邻域方向（4联通或8联通）
                if connectivity == 4:
                    directions = [(0, 1), (1, 0), (-1, 0), (0, -1)]
                else:
                    directions = [(0, 1), (1, 0), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]

                num = 0
                self.洪水填充_状态 = True

                while stack:
                    if not self.洪水填充_状态:
                        break
                    # 单次处理10个像素以控制动画速度
                    for _ in range(10):
                        if not stack:
                            break
                        x, y = stack.pop()
                        if visited[y, x] == 1:
                            continue

                        # 检查颜色差异
                        num += 1
                        if num % step == 0:
                            time.sleep(0.001)
                        current_color = img[y, x]
                        if np.all(np.abs(current_color - original_color) <= loDiff):
                            img[y, x] = fill_color
                            visited[y, x] = 1
                            # 添加邻域像素到栈
                            for dx, dy in directions:
                                nx, ny = x + dx, y + dy
                                if 0 <= nx < w and 0 <= ny < h:
                                    stack.append((nx, ny))
            img[img==30] = 0
            return img
        if self.主界面.checkBox_hongshuitianchogndonghua.isChecked():
            if 原图 is None:
                return
            if len(原图.shape) > 2:
                self.显示日志("请先二值化,再洪水填充")
                return 原图
            try:

                hs_v = int(hs_v)
            except Exception as e:
                self.显示日志(f"洪水填充参数异常:{e}")
                return 原图
            threading.Thread(target=cv设置洪水动画, args=(原图, hs_locs, 255, 5, 4, hs_v)).start()
        return 原图

    @catch_exception
    def 停止洪水填充(self):
        self.洪水填充_状态 = False

    @catch_exception
    def 获取洪水填充起始点(self, num):
        func = getattr(self.主界面,f"lineEdit_ts_hs_qishiweizhi{num}")
        func.setText(f"{self.mouse_x},{self.mouse_y}")

    @catch_exception
    def 调色_载入(self):
        if self.主界面.checkBox_tiaose_jietu.isChecked():
            if self.截图一次():
                self.图片_调色图 = self.图片_截图
        else:
            if self.载入本地图片():
                self.图片_调色图 = self.图片_本地图
        self.调色(self.图片_调色图)

    @catch_exception
    def 抓取句柄(self):
        # 定义左键虚拟键码 ‌:ml-citation{ref="2" data="citationList"}
        VK_LBUTTON = 0x01

        # 声明Windows API函数
        ctypes.windll.user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
        ctypes.windll.user32.GetAsyncKeyState.restype = wintypes.SHORT

        def is_left_button_pressed() -> bool:
            """判断鼠标左键是否处于按下状态"""
            state = ctypes.windll.user32.GetAsyncKeyState(VK_LBUTTON)
            return (state & 0x8000) != 0  # 检查最高位是否为1 ‌:ml-citation{ref="1,4" data="citationList"}

        while True:
            # 检测左键按下 ‌:ml-citation{ref="1" data="citationList"}
            if is_left_button_pressed():
                hwnd = self.dx.GetMousePointWindow()
                self.主界面.lineEdit_jubing.setText(f"{hwnd}")
            else:
                break

    @catch_exception
    def 记录坐标与二值化参数(self):
        if self.x == -1:
            self.显示日志("未找到坐标")
            return
        path = self.主界面.lineEdit_map_lujing.text()
        if not path or not os.path.exists(path):
            self.显示日志("请先设置[地图优化]路径")
            return

        with open(path, "a", encoding="utf-8") as fp:
            h1, s1, v1, h2, s2, v2, t_min, t_max, back_data, fs_value, pz_value, hs_loc, hs_v = self.获取调色参数()
            auto = self.主界面.checkBox_ts_zidongshibie.isChecked()
            hsv_flag = self.主界面.checkBox_zhezhao.isChecked()
            x = self.x
            y = self.y
            t_flag = self.主界面.checkBox_erzhihua.isChecked()
            value = [auto, hsv_flag, x, y, h1, s1, v1, h2, s2, v2, t_flag, t_min, t_max]
            fp.write(f"{value}\n")
            self.显示日志(f"记录:{value}")

    @catch_exception
    def 打开_地图优化(self):
        # pyqt5弹出文件选择框
        path, _ = QFileDialog.getOpenFileName(None, "选择文件", 图片目录, "Image Files (*.txt *.ini)")
        if not os.path.exists(path):
            self.显示日志("路径不存在")
            return False
        with open(path, "r", encoding="utf-8") as fp:
            self.主界面.lineEdit_map_lujing.setText(path)
            self.主界面.textBrowser_map_text.clear()
            self.主界面.textBrowser_map_text.setText(fp.read())
        self.显示日志(f"已载入 {path}")
        return True

    @catch_exception
    def 地图优化_载入(self):
        path = self.主界面.lineEdit_map_lujing.text()
        if not path or not os.path.exists(path):
            self.显示日志("地图优化路径为空or地图优化路径不存在")
            return False

        with open(path, "r", encoding="utf-8") as fp:
            self.主界面.textBrowser_map_text.clear()
            self.主界面.textBrowser_map_text.setText(fp.read())
            self.显示日志(f"已载入 {path}")

    @catch_exception
    def 获取调色参数(self):
        h1 = self.主界面.horizontalSlider_1_h_min.value()
        s1 = self.主界面.horizontalSlider_2_s_min.value()
        v1 = self.主界面.horizontalSlider_3_v_min.value()
        h2 = self.主界面.horizontalSlider_4_h_max.value()
        s2 = self.主界面.horizontalSlider_5_s_max.value()
        v2 = self.主界面.horizontalSlider_6_v_max.value()
        t_min = self.主界面.horizontalSlider_erzhihua_min.value()
        t_max = self.主界面.horizontalSlider_erzhihua_max.value()
        back_data = self.主界面.lineEdit_tiaose_heibian.text()
        fs_value = self.主界面.horizontalSlider_tiaose_fushi.value()
        pz_value = self.主界面.horizontalSlider_tiaose_pengzhang.value()
        hs_locs = []
        for i in range(1,5):
            func = getattr(self.主界面,f"lineEdit_ts_hs_qishiweizhi{i}")
            hs_loc = func.text()
            hs_locs.append(hs_loc)
        hs_v = self.主界面.lineEdit_ts_hs_tianchongsudu.text()
        return h1, s1, v1, h2, s2, v2, t_min, t_max, back_data, fs_value, pz_value, hs_locs, hs_v

    @catch_exception
    def 寻路测试_打开规划地图(self):
        # pyqt5弹出文件选择框
        temp = self.主界面.lineEdit_xl_guihuaditu_lujing.text()
        if temp:
            path_dir = temp
        else:
            path_dir = 图片目录
        # pyqt5弹出文件选择框
        file_path, _ = QFileDialog.getOpenFileName(None, "选择文件", path_dir, "Image Files (*.bmp *.png)")
        if not os.path.exists(file_path):
            self.显示日志("图片路径不存在")
            return False
        self.主界面.lineEdit_xl_guihuaditu_lujing.setText(file_path)
        return self.地图优化_载入地图()

    @catch_exception
    def 地图优化_载入地图(self):
        file_path = self.主界面.lineEdit_xl_guihuaditu_lujing.text()
        if not file_path:
            self.显示日志("地图路径为空")
            return False
        if not os.path.exists(file_path):
            self.显示日志("地图路径不存在")
            return False
        self.图片_寻路测试_地图 = CV(path=file_path).二值化(128, 255).img

        self.显示日志(f"已载入 {file_path}")
        return True

    @catch_exception
    def 寻路测试_打开连续路径(self):
        temp = self.主界面.lineEdit_xl_lianxulujing.text()
        if temp:
            path_dir = temp
        else:
            path_dir = 图片目录
        # pyqt5弹出文件选择框
        file_path, _ = QFileDialog.getOpenFileName(None, "选择文件", path_dir, "Image Files (*.txt *.ini)")
        if not os.path.exists(file_path):
            self.显示日志("图片路径不存在")
            return False
        self.主界面.lineEdit_xl_lianxulujing.setText(file_path)
        return self.地图优化_载入路径()

    @catch_exception
    def 地图优化_载入路径(self):
        file_path = self.主界面.lineEdit_xl_lianxulujing.text()
        if not file_path:
            self.显示日志("路径为空")
            return False
        if not os.path.exists(file_path):
            self.显示日志("路径不存在")
            return False
        with open(file_path, "r", encoding="utf-8") as fp:
            path_list = fp.read()
        self.主界面.textBrowser_xl_xunluguihua.setText(path_list)
        self.显示日志(f"已载入 {file_path}")
        return True

    @catch_exception
    def 寻路测试_获取起点坐标(self):
        self.主界面.lineEdit_xl_qishizuobiao.setText(f"{self.mouse_x},{self.mouse_y}")

    @catch_exception
    def 寻路测试_获取终点坐标(self):
        self.主界面.lineEdit_xl_zhogndianzuobiao.setText(f"{self.mouse_x},{self.mouse_y}")

    @catch_exception
    def 找到最近的点(self, thinned, loc):
        if thinned[loc[1], loc[0]]:
            return loc
        temp = thinned[loc[1], loc[0]]
        thinned[loc[1], loc[0]] = 0  # 排除自身
        white_points = np.argwhere(thinned == 255)
        white_points_xy = white_points[:, [1, 0]].astype(np.int32)
        target = np.array(loc, dtype=np.int32)  # 目标点坐标
        delta = white_points_xy - target  # # 差值矩阵计算（利用广播机制）‌
        sq_distances = np.sum(delta ** 2, axis=1)  # 计算每个点到目标点的距离‌
        min_index = np.argmin(sq_distances)  # 找到最近点索引
        loc2 = list(white_points_xy[min_index])
        thinned[loc[1], loc[0]] = temp
        return loc2

    @catch_exception
    def 寻路测试_生成路径规划(self):
        self.主界面.textBrowser_xl_xunluguihua.clear()

        if self.图片_寻路测试_地图 is None:
            self.显示日志("请先载入地图")
            return
        try:
            start_loc = self.主界面.lineEdit_xl_qishizuobiao.text()
            start_loc = tuple(map(int, start_loc.split(",")))
            end_loc = self.主界面.lineEdit_xl_zhogndianzuobiao.text()
            end_loc = tuple(map(int, end_loc.split(",")))
            if len(start_loc) != 2 or len(end_loc) != 2:
                self.显示日志("请输入正确的坐标")
                return
        except Exception as e:
            self.显示日志("请输入正确的坐标 起始坐标/终点坐标")
            return

        骨干网 = 生成骨干网(self.图片_寻路测试_地图)
        result = self.获取A星寻路轨迹(self.图片_寻路测试_地图, 骨干网, start_loc, end_loc)
        if type(result) == int:
            if result == -1:
                self.显示日志("起始点~骨干网:无法寻路")
                return
            if result == -2:
                self.显示日志("骨干网~骨干网:无法寻路")
                return
            if result == -3:
                self.显示日志("骨干网~终点:无法寻路")
                return
        self.主界面.textBrowser_xl_xunluguihua.setText(str(result))

    @catch_exception
    def 寻路测试_绘制路线(self):
        """改进型路径简化算法"""
        if self.图片_寻路测试_地图 is None:
            self.显示日志("请先载入地图")
            return
        text = self.主界面.textBrowser_xl_xunluguihua.toPlainText()
        if not text:
            self.显示日志("请先生成路径规划")
            return
        try:
            path_list = eval(text)
        except Exception as e:
            self.显示日志("请输入正确的路径规划")
            return
        name = self.主界面.pushButton_xl_huizhiluxian.text()
        if name == "显示绘制":
            image = copy.deepcopy(self.图片_寻路测试_地图)
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            # 绘制连续线段
            for i in range(len(path_list) - 1):
                cv2.line(image, path_list[i], path_list[i + 1], (0, 0, 255), 2)
            self.图片_寻路测试_地图_绘制路线 = image
            self.主界面.pushButton_xl_huizhiluxian.setText("关闭绘制")
        else:
            self.主界面.pushButton_xl_huizhiluxian.setText("显示绘制")

    @catch_exception
    def 寻路测试_显示地图(self):
        if self.图片_寻路测试_地图 is None:
            self.显示日志("请先载入规划地图")
            return
        name = self.主界面.pushButton_xl_xianshiditu.text()
        if name == "显示地图":
            self.主界面.pushButton_xl_xianshiditu.setText("关闭地图")
        elif name == "关闭地图":
            self.主界面.pushButton_xl_xianshiditu.setText("显示地图")

    @catch_exception
    def 寻路测试_开始寻路(self):
        if self.图片_寻路测试_地图 is None:
            self.显示日志("请先载入规划地图")
            return
        try:
            鼠标平滑度 = self.主界面.lineEdit_xl_shubiaopinghua.text()
            鼠标平滑度 = float(鼠标平滑度)
        except Exception as e:
            self.显示日志("鼠标平滑度输入错误,请输入小数")
            return
        text = self.主界面.lineEdit_xl_renwuzhongxinzuobiao.text()
        try:
            text = tuple(map(int, text.split(",")))
            x3, y3 = text
        except Exception as e:
            self.显示日志("请输入正确的中心坐标")
            return
        if self.主界面.checkBox_xl_lianxuyidong.isChecked():
            text = self.主界面.textBrowser_xl_xunluguihua.toPlainText()
            if not text:
                self.显示日志("请先添加坐标")
                return
            try:
                path_list = eval(text)
            except Exception as e:
                self.显示日志("请输入正确的连续移动的坐标")
                return
        else:
            try:
                start_loc = self.主界面.lineEdit_xl_qishizuobiao.text()
                start_loc = tuple(map(int, start_loc.split(",")))
                end_loc = self.主界面.lineEdit_xl_zhogndianzuobiao.text()
                end_loc = tuple(map(int, end_loc.split(",")))
                if len(start_loc) != 2 or len(end_loc) != 2:
                    self.显示日志("请输入正确的坐标")
                    return
            except Exception as e:
                self.显示日志("请输入正确的坐标 起始坐标/终点坐标")
                return
        if self.主界面.checkBox_xl_daoxuxunlu.isChecked():
            if self.主界面.checkBox_xl_lianxuyidong.isChecked():
                path_list = path_list[::-1]
            else:
                temp = start_loc
                start_loc = end_loc
                end_loc = temp

        if not self.设置截图键鼠模式():
            return
        if not self.显示寻路():
            return

        def 获取下一个坐标位置(x1, y1, x2, y2, x3, y3, r):
            dx = x2 - x1
            dy = y2 - y1
            θ = math.atan2(dy, dx)
            x4, y4 = (x3 + r * math.cos(θ), y3 + r * math.sin(θ))
            return x4, y4


        骨干网 = 生成骨干网(self.图片_寻路测试_地图)
        def 寻路到指定目的地(target):
            while True:
                if self.按键_状态:
                    break
                # 根据当前人物在地图中的坐标位置 和 下一个坐标位置，计算出斜率,在转成窗口坐标位置
                if self.x == -1:
                    time.sleep(0.1)
                    print("找不到坐标")
                    continue
                result = self.获取A星寻路轨迹(self.图片_寻路测试_地图, 骨干网, (self.x, self.y), target)
                if type(result) == int:
                    print("a星寻路失败")
                    continue
                if abs(target[0] - self.x) + (abs(target[1] - self.y)) <= 10:
                    self.显示日志("接近目的地")
                    return True
                if self.主界面.checkBox_xl_tiebian.isChecked():
                    result = 直线优化路径(result, self.图片_寻路测试_地图)
                next_index = 取直线的最远一个坐标(result, 鼠标平滑度)
                # 更新绘制路线
                self.开始寻路_实时路线 = result[0:next_index]
                x2, y2 = result[next_index]
                x4, y4 = 获取下一个坐标位置(self.x, self.y, x2, y2, x3, y3, 200)  # 三角函数公式计算
                self.dx.MoveTo(x4, y4)
                # 直线距离则按w冲刺
                if abs(x2 - self.x) + (abs(y2 - self.y)) > 15:
                    if self.主界面.checkBox_xl_anwhea.isChecked():

                        if gl_info.w技能上次释放时间:
                            if time.time() - gl_info.w技能上次释放时间 > 0.3:
                                self.dx.KeyPressChar("w")
                                time.sleep(0.01)
                                gl_info.w技能上次释放时间 = time.time()
                        else:
                            self.dx.KeyPressChar("w")
                            time.sleep(0.01)
                            gl_info.w技能上次释放时间 = time.time()
                # 间隔按a
                if self.主界面.checkBox_xl_anwhea.isChecked():
                    if gl_info.a技能上次释放时间:
                        if time.time() - gl_info.a技能上次释放时间 > 0.3:
                            self.dx.KeyPressChar("a")
                            time.sleep(0.01)
                            self.dx.KeyPressChar("a")
                            time.sleep(0.01)
                            gl_info.a技能上次释放时间 = time.time()
                    else:
                        self.dx.KeyPressChar("a")
                        time.sleep(0.01)
                        self.dx.KeyPressChar("a")
                        time.sleep(0.01)
                        gl_info.a技能上次释放时间 = time.time()
                time.sleep(0.1)

        def 近距离精确寻路(target):
            while True:
                if self.按键_状态:
                    break
                # 根据当前人物在地图中的坐标位置 和 下一个坐标位置，计算出斜率,在转成窗口坐标位置
                if self.x == -1:
                    time.sleep(0.1)
                    continue
                if abs(target[0] - self.x) <= 2 and (abs(target[1] - self.y)) <= 2:
                    self.显示日志("接近目的地,寻路完成")
                    return True
                x2, y2 = target
                x4, y4 = 获取下一个坐标位置(self.x, self.y, x2, y2, x3, y3, 70)  # 三角函数公式计算
                self.dx.MoveTo(x4, y4)

                self.dx.LeftDown()
                time.sleep(0.1)
                self.dx.LeftUp()
                # self.dx.LeftClick()
                time.sleep(0.5)

        self.dx.MoveTo(x3, y3)
        self.dx.LeftDown()

        if self.主界面.checkBox_xl_lianxuyidong.isChecked():
            for target in path_list:
                if not 寻路到指定目的地(target):
                    break
            self.dx.LeftUp()
        else:
            寻路到指定目的地(end_loc)
            self.dx.LeftUp()
            target = end_loc
        if self.主界面.checkBox_xl_mudidijingque.isChecked():
            近距离精确寻路(target)
        self.开始寻路_实时路线 = []
        self.按键_状态 = False
        # 关闭寻路窗口
        self.主界面.pushButton_xunlu.setText("关闭寻路")
        self.显示寻路_状态 = False

    @catch_exception
    def 寻路测试_添加坐标(self):
        text = self.主界面.textBrowser_xl_xunluguihua.toPlainText()
        if self.mouse_x == -1:
            self.显示日志("请先点击地图生成坐标")
            return
        if text:
            try:
                path_list = eval(text)
            except Exception as e:
                self.显示日志("请输入正确的路径规划")
                return
        else:
            path_list = []

        path_list.append((self.mouse_x, self.mouse_y))
        self.主界面.textBrowser_xl_xunluguihua.setText(str(path_list))

    @catch_exception
    def 寻路测试_清空坐标(self):
        self.主界面.textBrowser_xl_xunluguihua.clear()

    @catch_exception
    def 寻路测试_保存到连续路径(self):
        file_path = self.主界面.lineEdit_xl_lianxulujing.text()
        if not file_path:
            self.显示日志("请输入文件路径")
            return
        if not os.path.exists(file_path):
            self.显示日志("文件路径不存在")
            return
        with open(file_path, "w") as f:
            f.write(self.主界面.textBrowser_xl_xunluguihua.toPlainText())
        self.显示日志(f"保存成功:{file_path}")
        return True

    @catch_exception
    def 寻路测试_优化路径(self):
        """改进型路径简化算法"""
        if self.图片_寻路测试_地图 is None:
            self.显示日志("请先载入地图")
            return
        text = self.主界面.textBrowser_xl_xunluguihua.toPlainText()
        if not text:
            self.显示日志("请先生成路径规划")
            return
        try:
            path_list = eval(text)
        except Exception as e:
            self.显示日志("请输入正确的路径规划")
            return
        print(len(path_list))
        path_list = 直线优化路径(path_list, self.图片_寻路测试_地图)
        path_list2 = 补充直线(path_list)
        self.主界面.textBrowser_xl_xunluguihua.setText(str(path_list2))

    @catch_exception
    def 寻路测试_抓中心坐标(self):
        self._抓中心坐标(self.主界面.lineEdit_xl_renwuzhongxinzuobiao)

    @catch_exception
    def 地图拼接_开始记录(self):
        name = self.主界面.pushButton_pj_kaishijilu.text()
        if name == "开始记录":
            self.主界面.pushButton_pj_kaishijilu.setText("停止记录")
            self.图片_地图拼接_状态 = True
            def func():
                while self.图片_地图拼接_状态:
                    self.图片_地图拼接 = 拼接地图(self.图片_地图拼接,self.图片_截图_二值)
            threading.Thread(target=func).start()
        else:
            self.主界面.pushButton_pj_kaishijilu.setText("开始记录")
            self.图片_地图拼接_状态 = False

    @catch_exception
    def 地图拼接_显示地图(self):
        if self.图片_截图_二值 is None:
            self.显示日志("请先截图")
            return
        name = self.主界面.pushButton_pj_xianshiditu.text()
        if name == "显示地图":
            self.主界面.pushButton_pj_xianshiditu.setText("隐藏地图")

        else:
            self.主界面.pushButton_pj_xianshiditu.setText("显示地图")
            self.图片_地图拼接 = None

    @catch_exception
    def 地图拼接_保存地图(self):
        if self.图片_地图拼接 is None:
            self.显示日志("请先拼接地图")
            return
        time_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        file_name = 图片目录 + "/" + f"地图/地图拼接_{time_str}.bmp"
        CV(img=self.图片_地图拼接).保存图像(file_name)
        self.显示日志(f"保存成功:{file_name}")

    @catch_exception
    def 地图拼接_抓中心(self):
        self._抓中心坐标(self.主界面.lineEdit_pj_zhuazhongxin)

    @catch_exception
    def 地图拼接_探索寻路(self):
        """
        1.从当前位置和拼接地图，生成探索路径
        2.沿着探索路径移动
        3.到达探索路径，再返回1，反复循环
        4.直到无法生成探索路径，结束
        其他
            1.默认探索路径为贴边探索
            2.如果勾选了迷雾探索，则优先为最近点的迷雾探索

        :return:
        """
        pass

    @catch_exception
    def 地图拼接_生成探索路径(self):
        self.主界面.textBrowser_pj_tansuolujing.clear()

        if self.图片_地图拼接 is None:
            self.显示日志("请先拼接地图")
            return
        result = 生成探索路径(self.图片_地图拼接, (self.x,self.y))
        self.主界面.textBrowser_xl_xunluguihua.setText(str(result))

    @catch_exception
    def 地图拼接_显示绘制(self):
        """改进型路径简化算法"""
        if self.图片_地图拼接 is None:
            self.显示日志("请先记录拼接地图")
            return
        text = self.主界面.textBrowser_pj_tansuolujing.toPlainText()
        if not text:
            self.显示日志("请先生成探索路径")
            return
        try:
            path_list = eval(text)
        except Exception as e:
            self.显示日志("请输入正确的探索路径")
            return
        name = self.主界面.pushButton_pj_xianshihuizhi.text()
        if name == "显示绘制":
            self.主界面.pushButton_pj_xianshihuizhi.setText("关闭绘制")
            image = copy.deepcopy(self.图片_地图拼接)
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            # 绘制连续线段
            for i in range(len(path_list) - 1):
                cv2.line(image, path_list[i], path_list[i + 1], (0, 0, 255), 2)
            self.图片_地图拼接_绘制路线 = image

        else:
            self.主界面.pushButton_pj_xianshihuizhi.setText("显示绘制")
            self.图片_地图拼接_绘制路线 = None

    @catch_exception
    def _抓中心坐标(self, line):
        if not self.设置截图键鼠模式():
            return
        # 定义左键虚拟键码 ‌:ml-citation{ref="2" data="citationList"}
        VK_LBUTTON = 0x01

        # 声明Windows API函数
        ctypes.windll.user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
        ctypes.windll.user32.GetAsyncKeyState.restype = wintypes.SHORT

        def is_left_button_pressed() -> bool:
            """判断鼠标左键是否处于按下状态"""
            state = ctypes.windll.user32.GetAsyncKeyState(VK_LBUTTON)
            return (state & 0x8000) != 0  # 检查最高位是否为1 ‌:ml-citation{ref="1,4" data="citationList"}

        while True:
            # 检测左键按下 ‌:ml-citation{ref="1" data="citationList"}
            if is_left_button_pressed():
                x, y = self.dx.GetCursorPos()
                line.setText(f"{x},{y}")
            else:
                break

    @catch_exception
    def 窗口显示关闭总处理(self):
        """
        处理所有窗口的显示和关闭,为了避免注册主线程,这里另外使用线程处理
        :return:
        """
        # 添加一个字典来存储每个窗口的滚动位置
        self.window_scroll_positions = {}

        # 修改鼠标回调函数
        def create_mouse_callback(win_name):
            def on_mouse(event, x, y, flags, param):
                # 获取当前窗口的滚动位置
                scroll_y = self.window_scroll_positions.get(win_name, 0)

                # 计算相对于原图的坐标
                absolute_x = x
                absolute_y = y + scroll_y

                if event == cv2.EVENT_LBUTTONDOWN:
                    self.mouse_x = absolute_x
                    self.mouse_y = absolute_y
                    print(f"Clicked at (x={absolute_x}, y={absolute_y})")

            return on_mouse

        # 添加滚动条回调函数
        def create_scroll_callback(img, win_name):
            def on_scroll(pos):
                # 更新窗口的滚动位置
                self.window_scroll_positions[win_name] = pos
                y = cv2.getTrackbarPos("Y", win_name)

                win_w = cv2.getWindowImageRect(win_name)[2]
                win_h = cv2.getWindowImageRect(win_name)[3]

                y = max(0, min(y, img.shape[0] - win_h))
                cv2.setTrackbarPos("Y", win_name, y)
                roi = img[y:y + win_h, 0:win_w]
                cv2.imshow(win_name, roi)

            return on_scroll

        def show_window(image, image_name, name, open_name, x, y):
            if image is None:
                # 关闭窗口时清除状态
                if image_name in self.window_scroll_positions:
                    del self.window_scroll_positions[image_name]
                # 判断窗口是否存在,如果存在则关闭
                if cv2.getWindowProperty(image_name, cv2.WND_PROP_VISIBLE) > 0:
                    cv2.destroyWindow(image_name)
                return
            if name != open_name:
                # 判断窗口是否存在,如果不存在则创建
                if cv2.getWindowProperty(image_name, cv2.WND_PROP_VISIBLE) <= 0:
                    cv2.namedWindow(image_name, cv2.WINDOW_AUTOSIZE)
                    cv2.moveWindow(image_name, x, y)
                    # 创建鼠标回调函数
                    mouse_callback = create_mouse_callback(image_name)
                    cv2.setMouseCallback(image_name, mouse_callback)

                    on_scroll = create_scroll_callback(image, image_name)
                    cv2.createTrackbar("Y", image_name, 0, image.shape[0], on_scroll)
                y =  self.window_scroll_positions.get(image_name, 0)
                cv2.imshow(image_name, image[y:])
            else:
                # 判断窗口是否存在,如果存在则关闭
                if cv2.getWindowProperty(image_name, cv2.WND_PROP_VISIBLE) > 0:
                    cv2.destroyWindow(image_name)

        def waiKey(names):
            # 如果有窗口显示,则执行键盘监听
            for name in names:
                if "关闭" in name[2]:
                    cv2.waitKey(1)
                    return True

        def func():
            while self.窗口显示关闭总处理_状态:
                names = [
                    [self.图片_本地图, "image", self.主界面.pushButton_xianshibenditu.text(), "显示本地图",
                     GAME_WIDTH + 50 + 100, 0],
                    [self.图片_截图, "screen image", self.主界面.pushButton_xianshijietu.text(), "显示截图",
                     GAME_WIDTH + 50 + 100 - 120, 0],
                    [self.图片_截图_二值, "ezh image", self.主界面.pushButton_xianshijietu.text(), "显示截图",
                     GAME_WIDTH + 50 + 100 - 120, 160],

                    [self.图片_寻路, "xunLu image", self.主界面.pushButton_xunlu.text(), "显示寻路",
                     GAME_WIDTH + 50 + 100, 0],
                    [self.图片_寻路_二值, "xunLu ezh image", self.主界面.pushButton_xunlu.text(), "显示寻路",
                     GAME_WIDTH + 50 + 100 - 120, 0],

                    [self.图片_调色图, "ts image", self.主界面.pushButton_xianshitiaosetu.text(), "显示调色图",
                     GAME_WIDTH + 50 + 100, 0],
                    [self.图片_寻路测试_地图_绘制路线, "aStart image", self.主界面.pushButton_xl_huizhiluxian.text(),
                     "显示绘制", GAME_WIDTH + 50 + 100 - 300, 0],
                    [self.图片_寻路测试_地图, "map image", self.主界面.pushButton_xl_xianshiditu.text(), "显示地图",
                     GAME_WIDTH + 50 + 100, 0],
                    [self.image_test,"image test",self.主界面.pushButton_jietuceshi.text(),"截图测试",0,0]
                ]
                for image, image_name, name, open_name, x, y in names:
                    show_window(image, image_name, name, open_name, x, y)
                if not waiKey(names):
                    time.sleep(0.001)

            cv2.destroyAllWindows()
            self.窗口显示关闭总处理_状态 = True  # 表示关闭成功

        threading.Thread(target=func, daemon=True).start()

    @catch_exception
    def 按键监控(self):
        def func():
            while self.按键监控线程_状态:
                if ctypes.windll.user32.GetAsyncKeyState(0x73) & 0x8000 != 0:  # F4触发
                    self.显示日志("退出寻路")
                    self.按键_状态 = True
                time.sleep(0.001)
            self.按键监控线程_状态 = True

        threading.Thread(target=func, daemon=True).start()

    @catch_exception
    def 获取A星寻路轨迹(self, 可通行地图, 骨干网, start_loc, end_loc):
        start_loc2 = self.找到最近的点(骨干网, start_loc)
        end_loc2 = self.找到最近的点(骨干网, end_loc)
        ax = A_START()
        # result1 = ax.a_star(self.图片_寻路测试_地图, start_loc, start_loc2)
        result1 = 补充直线([start_loc, start_loc2])
        result2 = ax.a_star(骨干网, start_loc2, end_loc2)
        # result3 = ax.a_star(self.图片_寻路测试_地图, end_loc2, end_loc)
        result3 = 补充直线([end_loc2, end_loc])
        result = []
        if result1:
            result.extend(result1)
        elif start_loc == start_loc2:
            pass
        else:
            self.显示日志("起始点~骨干网:无法寻路")
            return -1
        if result2:
            result.extend(result2)

        else:
            self.显示日志("骨干网~骨干网:无法寻路")
            return -2
        if result3:
            result.extend(result3)
        elif end_loc == end_loc2:
            pass
        else:
            self.显示日志("骨干网~终点:无法寻路")
            return -3
        return result
