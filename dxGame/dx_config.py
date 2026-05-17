# -*- coding: utf-8 -*-
from dxGame.dx_core import *


class CaseSensitiveConfigParser:
    def __init__(self):
        self.data = {}

    def read(self, file, encoding="utf-8"):
        section = ""

        def func():
            for line in fp.readlines():
                if line.startswith('\ufeff'):
                    line = line[1:]  # 移除BOM
                line = line.strip()
                if not line:
                    continue
                # 跳过开头注释
                if len(line) >= 2 and line[:2] == "# ":
                    continue
                # 去掉结尾注释
                match = re.search(r'\s*#', line)
                if match:
                    line = line[:match.start()].strip()  # 去掉注释
                    comment = line[match.start():].strip()  # 注释
                else:
                    comment = ""
                # 判断是否是标题
                if line[0] == "[" and line[-1] == "]":
                    section = line[1:-1]
                    self.data[section] = {}
                    continue
                # 处理key,value
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                try:
                    value = ast.literal_eval(value)
                except Exception as e:
                    value = str(value)
                self.data[section][key] = value

        try:
            with open(file, encoding=encoding) as fp:
                func()
        except UnicodeDecodeError as e:
            with open(file, encoding="gbk") as fp:
                func()
        except SyntaxError as e:
            print("请检查是否使用了中文符号，比如“”等包裹字符串")
        except Exception as e:
            raise e

    def write(self, file, encoding="utf-8"):
        data = ""
        for section in self.data:
            data += f"[{section}]\n"
            for key, value in self.data[section].items():
                data += f"{key} = {value}\n"
        with open(file, "w", encoding=encoding) as fp:
            fp.write(data)


class ConfigHandler:
    """
    由于标准库ConfigParser,只支持字符串,经过封装后,将支持python数据类型
    基本数据类型:

        整数 (int): 例如 42, -5
        浮点数 (float): 例如 3.14, -2.7
        字符串 (str): 例如 "hello", 'world'
        布尔值 (bool): True, False
        空值 (None): None
        集合类型:

        列表 (list): 例如 [1, 2, 3], ["a", "b", "c"]
        元组 (tuple): 例如 (1, 2, 3), ("a", "b", "c")
        字典 (dict): 例如 {"key1": "value1", "key2": "value2"}
        集合 (set): 例如 {1, 2, 3}
        嵌套结构:

        列表嵌套列表: 例如 [[1, 2], [3, 4]]
        字典嵌套字典: 例如 {"outer": {"inner": "value"}}
        混合嵌套: 例如 {"list": [1, 2, 3], "tuple": (4, 5, 6)}
    不支持的类型
        任意函数调用:
        eval("sum([1, 2, 3])")：ast.literal_eval 不支持函数调用和方法调用。
        类实例化:

        eval("MyClass()")：ast.literal_eval 不支持类实例化。
        对象方法调用:

        eval("obj.method()")：ast.literal_eval 不支持对象方法调用。
        运算符表达式:

        eval("1 + 2")：ast.literal_eval 不支持解析数学表达式。
        Lambda表达式:

        eval("lambda x: x + 1")：ast.literal_eval 不支持 lambda 表达式。
        其他不安全或复杂的表达式:

        赋值语句: 例如 eval("a = 5")。
        导入语句: 例如 eval("import os")。
示例
    """

    def __init__(self, path=None):
        if path is None:
            path = os.path.join(os.path.dirname(__file__), 'config.ini')
        self.path = path
        self.config = CaseSensitiveConfigParser()
        self.data = {}

    def __getitem__(self, item):
        return self.data.get(item)

    def __setitem__(self, key, value):
        self.data[key] = value

    def get(self, key, default=None):
        return self.data.get(key,default)

    def 读取本地配置文件(self):
        self.config.read(self.path, encoding='utf-8')
        self.data = self.config.data

    def 写入本地配置文件(self):
        self.config.data = self.data
        self.config.write(self.path, encoding='utf-8')

    def 配置生成类(self, file_path, add_class_name=""):
        data = ""
        for section in self.data:
            data += f'class {section}{add_class_name}:\n'
            for key, value in self.data[section].items():
                data += f"\t{key} = {value}\n"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(data)

    def 添加(self, section, key, value):
        self.data.setdefault(section, {})[key] = value

    def 获取(self, section, key):
        return self.data.get(section, {}).get(key)

    def 删除(self, section, key):
        self.data.get(section, {}).pop(key, None)

    def 删除标题(self, section):
        self.data.pop(section, None)

    def 删除所有(self):
        self.data.clear()
