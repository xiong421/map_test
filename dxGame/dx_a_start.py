import time

from dxGame.dx_core import *
import cv2, numpy as np

class Node:
    def __init__(self, x, y, parent=None):
        self.x = x  # 节点的x坐标
        self.y = y  # 节点的y坐标
        self.parent = parent  # 父节点
        self.g = 0  # 从起点到当前节点的实际代价
        self.h = 0  # 当前节点到目标节点的估计代价

    def __lt__(self, other):
        return self.h < other.h  # 当f相同时，优先以最小的预估代价优先排序堆栈，这样靠近目标的速度稍微快一些

    def f(self):
        return self.g + self.h


class A_START:
    def __init__(self):
        self.start_time = 0
        self.sum_time = 0
        self.deltas = [(0, 1, 10), (0, -1, 10), (1, 0, 10), (-1, 0, 10),  # 右、左、下、上
                       (-1, -1, 14), (-1, 1, 14), (1, -1, 14), (1, 1, 14)  # 左上、右上、左下、右下
                       ]
        # self.deltas = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    def a_star(self, matrix, _start, _target, rows=(), cols=()):
        """

        :param matrix: 地图矩阵
        :param start: 开始行列
        :param target: 结束行列
        :param rows: 限制地图范围行，默认不限制
        :param cols: 限制地图范围列，默认不限制
        :return:
        """
        # 初始化
        start = Node(*_start)
        target = Node(*_target)
        min_rows, min_cols = rows if rows else 0, cols if cols else 0
        max_rows, max_cols = matrix.shape[:2]
        open_set = []
        heapq.heappush(open_set, (start.f(), start))  # 使用优先队列存储节点，按f值从小到大排序
        close_list = np.zeros(matrix.shape[:2], dtype=bool)
        close_list[start.y, start.x] = True  # 起始点开始标记为以访问

        # 开始遍历
        while open_set:
            # 计数器 += 1  # 衡量算法的计算量
            _, current = heapq.heappop(open_set)  # 弹出f值最小的节点
            if current.x == target.x and current.y == target.y:  # 到达目标节点
                return self.reconstruct_path(current)

            for dx, dy, l in self.deltas:
                nx = current.x + dx
                ny = current.y + dy

                if min_rows <= ny < max_rows and min_cols <= nx < max_cols and not (close_list[ny, nx]) and matrix[
                    ny, nx]:  # 判断该邻居节点是否在范围内，且没有遍历过，且可达
                    neighbor = Node(nx, ny)
                    neighbor.g = current.g + l  # 更新邻居节点的实际代价
                    neighbor.h = self.manhattan_distance(neighbor, target)  # 计算邻居节点到目标节点的估计代价
                    neighbor.parent = current  # 设置邻居节点的父节点为当前节点
                    heapq.heappush(open_set, (neighbor.f(), neighbor))  # 将邻居节点加入待访问的节点集合中
                    close_list[ny, nx] = True  # 添加到代表已经计算过代价，需要加入到关闭列表，避免下次在计算和添加

        return None

    @staticmethod
    def manhattan_distance(node, target):
        x, y = abs(node.x - target.x), abs(node.y - target.y)
        if x <= y:
            return 14 * x + abs(x - y) * 10
        else:
            return 14 * y + abs(x - y) * 10

        # return abs(node.x - target.x) + abs(node.y - target.y)

    @staticmethod
    def reconstruct_path(node):
        path = []
        while node.parent is not None:
            path.append((node.x, node.y))
            node = node.parent
        return list(reversed(path))


# 直线转坐标列表
def bresenham_line(p1, p2):
    x0, y0 = p1
    x1, y1 = p2
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    steep = dy > dx
    if steep:
        x0, y0 = y0, x0
        x1, y1 = y1, x1
        dx, dy = dy, dx
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    error = dx // 2
    points = []
    x, y = x0, y0
    for _ in range(dx + 1):
        points.append((y, x) if steep else (x, y))
        error -= dy
        if error < 0:
            y += sy
            error += dx
        x += sx
    return points


def is_safe(map_matrix, points):
    for x, y in points:
        if not (0 <= x < map_matrix.shape[1] and 0 <= y < map_matrix.shape[0]):
            return False
        if map_matrix[y, x] == 0:
            return False
    return True


def 直线优化路径(path_list, map_matrix):
    s = time.time()
    new_path_list = copy.deepcopy(path_list)
    while True:
        start_index = 0  # 起始点索引
        step_index = 4  # 最短间隔
        next_index = start_index + step_index
        temp_del_index_list = []
        while True:
            x1, y1 = new_path_list[start_index]
            if next_index >= len(new_path_list):
                break
            x2, y2 = new_path_list[next_index]
            # 计算 x1,y1 到 x2,y2的直线经过的近似点位
            points = bresenham_line((x1, y1), (x2, y2))
            # 计算这些点是否越界，如果不越界，则继续增大step_index
            if is_safe(map_matrix, points):
                temp = list(range(start_index + 1, next_index))
                temp_del_index_list.extend(temp)
            start_index = next_index
            next_index = next_index + step_index
        for index in temp_del_index_list[::-1]:
            new_path_list.pop(index)
        if not temp_del_index_list:
            break
    print("直线优化路径耗时：", time.time() - s)
    return new_path_list

def 补充直线(path_list):
    new_path_list = []
    length= len(path_list) - 1
    if length <= 2:
        return path_list
    for index in range(length):
        p1 = path_list[index]
        p2 = path_list[index + 1]
        points = bresenham_line(p1, p2)
        new_path_list.extend(points)
    return new_path_list





def cv设置洪水填充(img, seed_point, fill_color, loDiff=5, connectivity=4):
    """

    :param img: 图
    :param seed_point: 起始坐标(种子点)
    :param fill_color: 绘制颜色
    :param loDiff:  允许邻域像素比种子点更暗的最大差值
    :param connectivity: 邻居边界为4(上,下,左,右),可选为8(上,下,左,右,左上,左下,右上,右下)
    :return:
    """
    # 3. 洪水填充（填充颜色为白色，连通性为4邻域）
    h, w = img.shape
    if h <= seed_point[1] or w <= seed_point[0]:
        print("洪水填充坐标越界")
        return
    mask = np.zeros((h + 2, w + 2), dtype=np.uint8)  # 掩膜需比原图大2像素
    flags = connectivity | cv2.FLOODFILL_MASK_ONLY | (fill_color << 8)
    cv2.floodFill(img, mask, seed_point, fill_color, loDiff=(loDiff, loDiff, loDiff),
                  upDiff=(loDiff, loDiff, loDiff),
                  flags=flags)
    mask = mask[1:-1,1:-1]  # 去除边界
    return mask
def 是否是直线(points, threshold=0.3):
    # 提取点集的x和y坐标
    x = np.array([p[0] for p in points])
    y = np.array([p[1] for p in points])

    # 最小二乘法拟合直线
    A = np.vstack([x, np.ones(len(x))]).T
    coeffs, residuals, rank, singular_values = np.linalg.lstsq(A, y,
                                                               rcond=None)  # 正确解包返回值
    k, b = coeffs  # coeffs是一个数组，包含斜率和截距

    # 计算各点到直线的平均垂直距离
    distances = np.abs(k * x - y + b) / np.sqrt(k ** 2 + 1)
    avg_distance = np.mean(distances)

    return avg_distance < threshold
def 找到最近的点(thinned, loc,value=255):
    if thinned is None:
        return [-1,-1]
    if thinned[loc[1], loc[0]]:
        return loc
    thinned[loc[1], loc[0]] = 0  # 排除自身
    white_points = np.argwhere(thinned == value)
    white_points_xy = white_points[:, [1, 0]].astype(np.int32)
    target = np.array(loc, dtype=np.int32)  # 目标点坐标
    delta = white_points_xy - target  # # 差值矩阵计算（利用广播机制）‌
    sq_distances = np.sum(delta ** 2, axis=1)  # 计算每个点到目标点的距离‌
    min_index = np.argmin(sq_distances)  # 找到最近点索引
    loc2 = list(white_points_xy[min_index])
    return loc2
def 获取骨干网A星轨迹(骨干网,start_loc,end_loc):

    start_loc2 = 找到最近的点(骨干网, start_loc)
    end_loc2 = 找到最近的点(骨干网, end_loc)
    ax = A_START()
    result1 = 补充直线([start_loc, start_loc2])
    result2 = ax.a_star(骨干网, start_loc2, end_loc2)
    result3 = 补充直线([end_loc2, end_loc])
    result = result1 + result2 + result3
    return result

def 取直线的最远一个坐标(points,threshold=0.3):
    if len(points) <2:
        return

    start = 0
    end = 1
    while True:
        res = 是否是直线(points[start:end],threshold)
        if not res:
            return end - 1
        end += 1
        if end >= len(points):
            return end - 1
def 获取下一个坐标位置(x1, y1, x2, y2, x3, y3, r):
    dx = x2 - x1
    dy = y2 - y1
    θ = math.atan2(dy, dx)
    x4, y4 = (x3 + r * math.cos(θ), y3 + r * math.sin(θ))
    return int(x4), int(y4)

def 生成骨干网(image):
    骨干网 = cv2.ximgproc.thinning(image, thinningType=cv2.ximgproc.THINNING_ZHANGSUEN)
    return 骨干网
def 生成探索路径(map_image, start_loc):
    """
    1.找到最近的迷雾区域 迷雾值为128,以这位终点
    2.使用洪水填充，生成道路，在生成骨干网
    3.根据当前位置，骨干网，终点位置，生成路径
    :param map_image:
    :param start_loc:
    :return:
    """
    # 1.找到最近的迷雾区域 迷雾值为128,以这位终点
    end_loc = 找到最近的点(map_image, start_loc, 128)
    # 2.使用洪水填充，生成道路，在生成骨干网
    map_image[start_loc[1],start_loc[0]] = 0  # 设置种子点颜色为0
    map_image2 = cv设置洪水填充(map_image,start_loc, 255)
    # 3.生成骨干网,在根据(骨干网，当前位置,终点位置)，生成路径
    骨干网 = 生成骨干网(map_image2)
    result = 获取骨干网A星轨迹(骨干网, start_loc, end_loc)
    return result

class 地图拼接:
    def __init__(self):
        self.now_loc = -1,-1
        self.val = 0.5
        self.output_img = None
        self.fg = False
    def 拼接地图(self, img2, mask=None):
        """
        self.outpu_img解释如下
        0:表示已探索无道路颜色
        64:表示补充边界颜色
        128:表示迷雾
        255:表示已探索道路颜色
        :param img2:新增二值化图
        :param mask:迷雾区域
        :return:
        """
        if self.output_img is None:
            self.output_img = img2
            self.output_img = np.where(mask == 255, 128, self.output_img)
            return self.output_img
        # 切割出中心图
        step = 2
        h1, w1 = img2.shape[:2]
        h1, w1 = int(h1 / step), int(w1 / step)

        img2_crop = img2[int(h1 / 2):int(h1 + h1 / 2), int(w1 / 2):int(w1 + w1 / 2)]

        # img1_y1 = 0
        # img1_y2 = self.output_img.shape[0]
        # img1_x1 = 0
        # img1_x2 = self.output_img.shape[1]
        # # 使用中心找图
        # result = cv2.matchTemplate(self.output_img[img1_y1:img1_y2, img1_x1:img1_x2], img2_crop, cv2.TM_CCOEFF_NORMED)

        if self.now_loc[0] == -1:
            img1_y1 = 0
            img1_y2 = self.output_img.shape[0]
            img1_x1 = 0
            img1_x2 = self.output_img.shape[1]
            result = cv2.matchTemplate(self.output_img[img1_y1:img1_y2, img1_x1:img1_x2], img2_crop, cv2.TM_CCOEFF_NORMED)
        else:
            m_length = 30
            img1_x1 = self.now_loc[0] - img2_crop.shape[1] // 2 - m_length
            img1_y1 = self.now_loc[1] - img2_crop.shape[0] // 2 - m_length

            img1_x2 = self.now_loc[0] + img2_crop.shape[1] // 2 + m_length
            img1_y2 = self.now_loc[1] + img2_crop.shape[0] // 2 + m_length

            # y2-y1要大于等于h1,且为正整数,如果y1为负数,则y2+同样的abs()
            # x2-x1要大于等于w1,且为正整数
            if img1_y1 < 0:
                img1_y1 = 0
                img1_y2 = min(img1_y2 - img1_y1, self.output_img.shape[0])
            if img1_x1 < 0:
                img1_x1 = 0
                img1_x2 = min(img1_x2 - img1_x1, self.output_img.shape[1])
            result = cv2.matchTemplate(self.output_img[img1_y1:img1_y2, img1_x1:img1_x2], img2_crop, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        if max_val == 1.0:
            return self.output_img
        if max_val > self.val:
            print("匹配成功",max_val)
            x, y = max_loc
            self.now_loc = x + img1_x1 + img2_crop.shape[1] // 2, y + img1_y1 + img2_crop.shape[0] // 2
            x = x - int(w1 / 2) + img1_x1
            y = y - int(h1 / 2) + img1_y1

            # img1漏出的部分拼接到img2
            # 创建一个输出图像
            if x == y == 0:
                return
            x1, y1 = abs(x), abs(y)
            h, w = self.output_img.shape[:2]
            h2, w2 = img2.shape[:2]
            H = h + y1 if y < 0 else max(h, y1 + h2)
            W = w + x1 if x < 0 else max(w, x1 + w2)
            output_img = np.full(shape=(H, W), fill_value=64, dtype=np.uint8)

            y2 = y1 + h2 if y1 + h2 < H else H
            y1 = y2 - h2 if y2 - y1 < h2 else y1
            x2 = x1 + w2 if x1 + w2 < W else W
            x1 = x2 - w2 if x2 - x1 < w2 else x1


            if x >= 0 and y >= 0:
                i_y1,i_y2,i_x1,i_x2= y1,y1 + h2, x1,x2
                o_y1, o_y2, o_x1, o_x2 = 0,h,0,w

            elif x >= 0 and y < 0:
                i_y1, i_y2, i_x1, i_x2 = 0, h2, x1, x2
                o_y1, o_y2, o_x1, o_x2 = abs(y), abs(y) + h, 0, w

            elif x < 0 and y >= 0:
                i_y1, i_y2, i_x1, i_x2 = y1, y2, 0, w2
                o_y1, o_y2, o_x1, o_x2 = 0, h, abs(x), abs(x) + w

            elif x < 0 and y < 0:
                i_y1, i_y2, i_x1, i_x2 = 0, h2, 0, w2
                o_y1, o_y2, o_x1, o_x2 = abs(y), abs(y) + h, abs(x), abs(x) + w
            else:
                print(f"坐标异常:{x=},{y=}")
                raise ValueError("坐标异常")

            img2 = np.where(mask == 255, 128, img2)
            output_img[o_y1:o_y2, o_x1:o_x2] = self.output_img
            output_img_area = output_img[i_y1:i_y2, i_x1:i_x2]
            output_img[i_y1:i_y2, i_x1:i_x2] = np.where(
                (output_img_area == 64) | (output_img_area == 128) | (output_img_area == 0),
                img2,
                output_img_area
            )
            self.output_img = output_img
        return self.output_img

    def 计算圆心到某个轮廓背后的扇形区域(self, img, cnt):
        # 找到轮廓在所有点中的最小和最大x坐标
        min_x, max_x = np.min(cnt[:, 0, 0]), np.max(cnt[:, 0, 0])
        # 找到最左边和最右边的点
        point_A = cnt[np.argmin(cnt[:, 0, 0])][0]
        point_B = cnt[np.argmax(cnt[:, 0, 0])][0]
        # 新增：找到最上和最下点
        min_y, max_y = np.min(cnt[:, 0, 1]), np.max(cnt[:, 0, 1])
        point_C = cnt[np.argmin(cnt[:, 0, 1])][0]
        point_D = cnt[np.argmax(cnt[:, 0, 1])][0]
        if abs(max_x - min_x) < abs(max_y - min_y):
            points = [point_C, point_D]
        else:
            points = [point_A, point_B]

        # 图像尺寸
        height, width = img.shape[:2]
        O = width // 2, height // 2
        result = []
        for point in points:
            # 定义中心点O和经过点A
            A = list(point)

            # 计算方向向量
            dx = A[0] - O[0]
            dy = A[1] - O[1]

            # 处理特殊方向（垂直/水平线）
            if dx == 0:  # 垂直线
                end_y = 0 if dy < 0 else height - 1
                end_point = (O[1], end_y)
            elif dy == 0:  # 水平线
                end_x = 0 if dx < 0 else width - 1
                end_point = (end_x, O[0])
            else:  # 一般方向
                # 计算与四条边界的交点参数
                t_left = -O[0] / dx
                t_right = (width - 1 - O[0]) / dx
                t_top = -O[1] / dy
                t_bottom = (height - 1 - O[1]) / dy
                # 筛选正向延伸的有效参数
                valid_t = [t for t in [t_left, t_right, t_top, t_bottom] if t > 0]
                t = min(valid_t)
                # 计算终点坐标并确保不越界
                end_x = int(O[0] + dx * t)
                end_y = int(O[1] + dy * t)
                x,y = np.clip(end_x, 0, width - 1), np.clip(end_y, 0, height - 1)
                end_point = (int(x),int(y))
            result.append([point, end_point])
        # 绘制直线
        mask = np.zeros_like(img)
        for a, b in result:
            cv2.line(mask, a, b, 255, 2)
        # 绘制填充cnt轮廓到mask上
        cv2.drawContours(mask, [cnt], 0, 255, -1)
        mask = cv设置洪水填充(mask, O, 255, 4)
        # 反转颜色
        mask = 255 - mask
        return mask


if __name__ == '__main__':
    points = []
    index = 取直线的最远一个坐标(points)
    print(index)

