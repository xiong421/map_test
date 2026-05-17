import json
import os

from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt

class PYQT存档控制器:
    """
    pyqt5存儲對象，讀取，保存，更新
    """

    def __init__(self, json_path, qt_object):
        """
        讀取json路徑，用於存儲多個界面對象，
        :param json_path: json路徑
        :param qt_object: 界面對象
        """
        self.json_path = json_path
        self.data = {}  # 存儲便利的界面數據
        self.qt_object = qt_object
        self.读取本地文件到缓存()


    def 读取本地文件到缓存(self):
        # 如果文件不存在，则创建目录，创建配置文件,写入空字典
        if not os.path.exists(self.json_path):
            dir_name = os.path.dirname(self.json_path)
            os.makedirs(dir_name,exist_ok=True)
            with open(self.json_path,'w',encoding="utf-8") as f:
                f.write(json.dumps({}))

        # 读取配置
        with open(self.json_path, 'r', encoding='utf-8') as f:
            try:
                self.data = json.load(f)
            except:
                self.data = {}

    def 保存(self,table_col_check_list=None):
        self.更新界面数据到缓存(table_col_check_list)
        with open(self.json_path, 'w', encoding='utf-8') as f:
            # self.data = {k: self.data[k] for k in sorted(self.data)}
            json.dump(self.data, f, ensure_ascii=False, indent=4)

    def 更新界面数据到缓存(self,table_col_check_list=None):
        """
        更新pyqt5中的所有內容到self.data
        QtWidgets為主窗口
            1、表格 tableWidget
            2、輸入框 QLineEdit
            3、內容 QTextEdit
            4、下拉框 QComboBox
            5，多選框 QCheckBox
            6，單選框 QRadioButton
        :return:
        """
        self.data = {}
        # 便利所有表格
        for child in self.qt_object.findChildren(QtWidgets.QTableWidget):
            # 獲取表格有所列名稱
            column_count = child.columnCount()  # 获取列数量
            column_names = []  # 创建一个列表来存储所有的列名称
            for column in range(column_count):  # 遍历每一列并获取其名称
                header_item = child.horizontalHeaderItem(column)
                if header_item is not None:
                    column_names.append(header_item.text())
                else:
                    column_names.append('')  # 如果没有设置列名称，则添加空字符串
            name = child.objectName()
            self.data[name] = {}
            for row in range(child.rowCount()):
                self.data[name][str(row)] = {}
                for col in range(child.columnCount()):
                    # 存儲{列名稱:列值}
                    header_name = column_names[col]
                    item = child.item(row, col)
                    check_flag = self.check_item_status(item)
                    if table_col_check_list and col in table_col_check_list:
                    # 如果ItemIsUserCheckable被设置，再检查checkState
                    # if check_flag:
                        self.data[name][str(row)][header_name] = [child.item(row, col).text(), check_flag]
                    else:
                        self.data[name][str(row)][header_name] = child.item(row, col).text()

        # 遍历所有输入框，获取输入框的值，保存到config
        for child in self.qt_object.findChildren(QtWidgets.QLineEdit):
            value = child.text()
            self.data[child.objectName()] = child.text()
        # 遍历所有Text
        for child in self.qt_object.findChildren(QtWidgets.QTextEdit):
            self.data[child.objectName()] = child.toPlainText()
        # 保存所有的下拉框的值
        for child in self.qt_object.findChildren(QtWidgets.QComboBox):
            self.data[child.objectName()] = child.currentIndex()
        # 保存所有的checkBox的值
        for child in self.qt_object.findChildren(QtWidgets.QCheckBox):
            self.data[child.objectName()] = child.isChecked()
        # 保存所有的radioButton的值
        for child in self.qt_object.findChildren(QtWidgets.QRadioButton):
            self.data[child.objectName()] = child.isChecked()
        # 保存所有滑块
        for child in self.qt_object.findChildren(QtWidgets.QSlider):
            self.data[child.objectName()] = child.value()

    def 更新缓存到界面(self,table_col_check_list=None):
        """

        :param table_col_check_list: 要打勾的列
        :return:
        """
        # 便利所有表格
        for child in self.qt_object.findChildren(QtWidgets.QTableWidget):
            # 獲取表格有所列名稱
            column_count = child.columnCount()  # 获取列数量
            column_names = []  # 创建一个列表来存储所有的列名称
            for column in range(column_count):  # 遍历每一列并获取其名称
                header_item = child.horizontalHeaderItem(column)
                if header_item is not None:
                    column_names.append(header_item.text())
                else:
                    column_names.append('')  # 如果没有设置列名称，则添加空字符串
            name = child.objectName()
            table_dict = self.data.setdefault(name, {})
            child.setRowCount(len(table_dict))  # 設置表格行數
            for row in range(child.rowCount()):
                value_dict = table_dict.setdefault(str(row), {})
                for col in range(child.columnCount()):
                    # 设置單元格
                    header_text = column_names[col]
                    res = value_dict.setdefault(header_text, "")
                    if res:
                        if isinstance(res, list):
                            value, check = res
                        else:
                            value, check = res, ""
                    else:
                        value, check = "", ""
                    # 先判断之前的单元格对象是否存在，如村则直接修改，不存在则创建在修改
                    item = child.item(row,col)
                    if item is None:
                        item = QtWidgets.QTableWidgetItem(value)
                    else:
                        item.setText(value)
                    item.setTextAlignment(Qt.AlignCenter)  # 居中
                    child.setItem(row, col, item)  # 如果value变化，或者item新建，则触发信号槽
                    if table_col_check_list and col in table_col_check_list:
                        check_flag = Qt.Checked if check == "1" else Qt.Unchecked
                        item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                        item.setCheckState(check_flag)
                    # else:
                    #     item.setFlags(item.flags() & ~Qt.ItemIsUserCheckable)
        # 读取配置,设置所有输入框的值
        for child in self.qt_object.findChildren(QtWidgets.QLineEdit):
            child.setText(self.data.setdefault(child.objectName(), ""))
        # 读取配置,设置所有Text的值
        for child in self.qt_object.findChildren(QtWidgets.QTextEdit):
            child.setPlainText(self.data.setdefault(child.objectName(), ""))
        # 读取配置,设置所有CheckBox的值
        for child in self.qt_object.findChildren(QtWidgets.QCheckBox):
            child.setChecked(self.data.setdefault(child.objectName(), False))
        # 读取配置,设置所有单选框的值
        for child in self.qt_object.findChildren(QtWidgets.QRadioButton):
            child.setChecked(self.data.setdefault(child.objectName(), False))
        # 读取配置,设置所有下拉框的值
        for child in self.qt_object.findChildren(QtWidgets.QComboBox):
            index = self.data.setdefault(child.objectName(), 0)
            child.setCurrentIndex(index)
        # 读取配置,设置所有滑块的值
        for child in self.qt_object.findChildren(QtWidgets.QSlider):
            value = self.data.setdefault(child.objectName(), 0)
            child.setValue(value)
    def check_item_status(self, item):
        if item.flags() & Qt.ItemIsUserCheckable:
            check_state = item.checkState()
            was_set = check_state != Qt.Unchecked
            return "1" if was_set else "0"
        else:
            return ""

