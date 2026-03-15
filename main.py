import sys
import math
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QGridLayout, QLabel, QLineEdit,
                             QPushButton, QComboBox, QMessageBox, QDialog,
                             QListWidget, QListWidgetItem, QStackedWidget,
                             QFrame, QSpinBox, QDoubleSpinBox)
from PyQt5.QtCore import Qt, pyqtSignal, QObject, QTimer, QSize
from PyQt5.QtGui import QFont, QPalette, QColor, QPainter, QBrush, QPen, QPixmap

# ==================== Константы ====================
PI = 3.14159265359

# Состояния для трассировки молекул
EXIT = -1
NOT_FOUND = 0
FOUND = 1


# ==================== Класс для создания иконок фигур ====================
class FigureIcon:
    """Класс для создания иконок фигур"""

    @staticmethod
    def create_cylinder_icon(size=32, color="#1976D2"):
        """Создание иконки цилиндра"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        # Рисуем цилиндр (вид сбоку)
        pen = QPen(QColor(color), 2)
        painter.setPen(pen)

        # Верхний эллипс
        painter.drawEllipse(8, 5, 16, 8)

        # Нижний эллипс
        painter.drawEllipse(8, 19, 16, 8)

        # Боковые линии
        painter.drawLine(8, 9, 8, 23)
        painter.drawLine(24, 9, 24, 23)

        # Штриховка для объема
        pen.setColor(QColor(color).lighter(120))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawLine(12, 7, 12, 21)
        painter.drawLine(16, 6, 16, 20)
        painter.drawLine(20, 7, 20, 21)

        painter.end()
        return pixmap

    @staticmethod
    def create_disk_icon(size=32, color="#9C27B0"):
        """Создание иконки диска (кольца)"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        # Рисуем диск (вид сбоку - прямоугольник с отверстием)
        pen = QPen(QColor(color), 2)
        painter.setPen(pen)
        brush = QBrush(QColor(color).lighter(130))
        painter.setBrush(brush)

        # Внешний контур (прямоугольник)
        painter.drawRect(8, 8, 16, 16)

        # Внутреннее отверстие (белый прямоугольник)
        painter.setBrush(Qt.white)
        painter.setPen(QPen(Qt.white, 1))
        painter.drawRect(12, 12, 8, 8)

        # Восстанавливаем перо для контура отверстия
        painter.setPen(QPen(QColor(color), 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(12, 12, 8, 8)

        # Добавляем небольшие линии для обозначения толщины
        painter.drawLine(20, 12, 20, 20)
        painter.drawLine(12, 12, 12, 20)

        painter.end()
        return pixmap

    @staticmethod
    def create_portal_icon(size=32, color="#4CAF50"):
        """Создание иконки портала (выхода)"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        # Рисуем портал (круг со стрелкой наружу)
        pen = QPen(QColor(color), 2)
        painter.setPen(pen)

        # Круг
        painter.drawEllipse(8, 8, 16, 16)

        # Стрелка наружу
        painter.drawLine(16, 16, 24, 8)
        painter.drawLine(20, 8, 24, 8)
        painter.drawLine(24, 8, 24, 12)

        painter.end()
        return pixmap


# ==================== Кастомный элемент списка с иконкой ====================
class FigureListItem(QWidget):
    """Виджет для элемента списка фигур с иконкой"""

    def __init__(self, figure_type, description, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 2, 5, 2)

        # Создаем иконку в зависимости от типа фигуры
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(32, 32)

        if figure_type == "Цилиндр":
            self.icon_label.setPixmap(FigureIcon.create_cylinder_icon())
        elif figure_type == "Диск":
            self.icon_label.setPixmap(FigureIcon.create_disk_icon())
        elif figure_type == "Портал":
            self.icon_label.setPixmap(FigureIcon.create_portal_icon())

        layout.addWidget(self.icon_label)

        # Текст описания
        self.text_label = QLabel(description)
        self.text_label.setStyleSheet("font-size: 10pt;")
        layout.addWidget(self.text_label)

        layout.addStretch()
        self.setLayout(layout)


# ==================== Структуры данных ====================
class Coordinates:
    """Координаты точки и направляющий вектор"""

    def __init__(self):
        self.flag = 0
        self.p1 = 0.0
        self.p2 = 0.0
        self.p3 = 0.0
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.index = 0

    def set_from_random(self, other):
        """Установка координат из структуры RandomValues"""
        self.p1 = math.sin((other.teta * PI) / 180) * math.cos((other.gamma * PI) / 180)
        self.p2 = math.sin((other.teta * PI) / 180) * math.sin((other.gamma * PI) / 180)
        self.p3 = math.cos((other.teta * PI) / 180)

        if other.height != 0:
            # Для цилиндра
            self.x = other.radius * math.cos((other.fi * PI) / 180)
            self.y = other.radius * math.sin((other.fi * PI) / 180)
            self.z = other.height
            self.index = other.index
        else:
            # Для диска
            self.x = other.point * math.cos((other.fi * PI) / 180)
            self.y = other.point * math.sin((other.fi * PI) / 180)
            self.z = other.z_coord
            self.index = other.index


class RandomValues:
    """Случайные значения для генерации молекулы"""

    def __init__(self):
        self.index = 0
        self.height = 0.0
        self.fi = 0.0
        self.teta = 0.0
        self.gamma = 0.0
        self.point = 0.0
        self.radius = 0.0
        self.z_coord = 0.0


class Coeficients:
    """Коэффициенты распределения"""

    def __init__(self):
        self.CylinderCoef = 0.0
        self.DiskCoef = 0.0


class FindingCylinder:
    """Результат поиска цилиндра по высоте"""

    def __init__(self):
        self.index = 0
        self.diff = 0.0


# ==================== Базовый класс стены ====================
class Wall:
    """Базовый класс для всех геометрических элементов"""
    indexNumber = -1
    coordinateZ = 0
    coordinateZMap = {}  # словарь: индекс -> координата Z

    def __init__(self):
        Wall.indexNumber += 1
        self.name = "Wall"
        self.index = Wall.indexNumber

    def __del__(self):
        pass


# ==================== Производные классы ====================
class Disk(Wall):
    """Диск (кольцевая перегородка)"""

    def __init__(self, radiusOutside, radiusInside):
        super().__init__()
        self.name = "Disk"
        self.radiusInsideDisk = radiusInside
        self.radiusOutsideDisk = radiusOutside
        self.portal = False  # True если это поверхность вылета
        self.location = True  # True - сверху, False - снизу
        Wall.coordinateZMap[self.index] = Wall.coordinateZ


class Cylinder(Wall):
    """Цилиндр (боковая поверхность)"""

    def __init__(self, radiusOutside, height):
        super().__init__()
        self.name = "Cylinder"
        self.radiusOutsideCylinder = radiusOutside
        self.Height = height
        Wall.coordinateZ += height
        Wall.coordinateZMap[self.index] = Wall.coordinateZ


# ==================== Генератор случайных величин ====================
class Generator:
    """Генератор случайных параметров для молекул"""

    def __init__(self):
        self.flag = True
        self.indexVector = []

    def generator_monte_carlo_height(self):
        """Случайная высота от 0 до общей высоты модели"""
        return random.uniform(0, Wall.coordinateZ)

    def generator_monte_carlo_fi(self):
        """Случайный угол фи (0-360)"""
        return random.uniform(0, 360)

    def generator_monte_carlo_teta(self):
        """Случайный угол тета (0-180)"""
        return random.uniform(0, 180)

    def generator_monte_carlo_gamma(self):
        """Случайный угол гамма (0-180)"""
        return random.uniform(0, 180)

    def generator_monte_carlo_cylinder(self):
        """Генерация параметров для цилиндра"""
        values = RandomValues()
        values.height = self.generator_monte_carlo_height()
        values.fi = self.generator_monte_carlo_fi()
        values.teta = self.generator_monte_carlo_teta()
        values.gamma = self.generator_monte_carlo_gamma()

        # Находим индекс цилиндра по высоте
        coord = self.find_cylinder_index(values.height)
        if coord.index < len(vector):
            cyl = vector[coord.index]
            if isinstance(cyl, Cylinder):
                values.radius = cyl.radiusOutsideCylinder
                values.index = coord.index

        return values

    def generator_monte_carlo_gvector(self, coordinates):
        """Генерация направляющего вектора"""
        teta = self.generator_monte_carlo_teta()
        gamma = self.generator_monte_carlo_gamma()
        teta = (teta * PI) / 180
        gamma = (gamma * PI) / 180
        coordinates.p1 = math.sin(teta) * math.cos(gamma)
        coordinates.p2 = math.sin(teta) * math.sin(gamma)
        coordinates.p3 = math.cos(teta)
        return coordinates

    def look_disk_indexes(self):
        """Поиск индексов всех дисков"""
        self.indexVector.clear()
        for i, wall in enumerate(vector):
            if isinstance(wall, Disk):
                self.indexVector.append(i)
        self.flag = False

    def is_disk_in_vector(self):
        """Проверка наличия дисков в векторе"""
        for wall in vector:
            if isinstance(wall, Disk):
                return True
        return False

    def generator_monte_carlo_index(self):
        """Генерация случайного индекса диска"""
        if not self.indexVector and not self.is_disk_in_vector():
            raise Exception("Vector is empty")

        if self.flag:
            self.look_disk_indexes()

        if not self.indexVector:
            return 0

        # Исключаем порталы из выбора, если они есть
        start_idx = 0
        end_idx = len(self.indexVector) - 1

        # Проверяем первый диск на портал
        first_disk = vector[self.indexVector[0]]
        if isinstance(first_disk, Disk) and first_disk.portal:
            start_idx = 1

        # Проверяем последний диск на портал
        last_disk = vector[self.indexVector[-1]]
        if isinstance(last_disk, Disk) and last_disk.portal:
            end_idx = len(self.indexVector) - 2

        if start_idx > end_idx:
            return self.indexVector[0]

        idx = random.randint(start_idx, end_idx)
        return self.indexVector[idx]

    def generator_monte_carlo_point(self, index):
        """Генерация случайной точки на диске"""
        wall = vector[index]
        if isinstance(wall, Disk):
            first_point = wall.radiusInsideDisk
            twice_point = wall.radiusOutsideDisk
            return random.uniform(first_point, twice_point)
        return 0

    def generator_monte_carlo_disk(self):
        """Генерация параметров для диска"""
        values = RandomValues()
        values.index = self.generator_monte_carlo_index()
        values.fi = self.generator_monte_carlo_fi()
        values.point = self.generator_monte_carlo_point(values.index)
        values.teta = self.generator_monte_carlo_teta()
        values.gamma = self.generator_monte_carlo_gamma()
        values.z_coord = Wall.coordinateZMap[values.index]
        return values

    def cylinders_area(self):
        """Вычисление суммарной площади цилиндров"""
        area = 0
        for wall in vector:
            if isinstance(wall, Cylinder):
                area += wall.Height * 2 * PI * wall.radiusOutsideCylinder
        return area

    def disk_area(self):
        """Вычисление суммарной площади дисков (исключая порталы)"""
        area = 0
        for wall in vector:
            if isinstance(wall, Disk) and not wall.portal:
                area += 2 * PI * (pow(wall.radiusOutsideDisk, 2) - pow(wall.radiusInsideDisk, 2))
        return area

    def distribution(self):
        """Вычисление коэффициентов распределения"""
        coef = Coeficients()
        area_cylinders = self.cylinders_area()
        area_disk = self.disk_area()
        total = area_cylinders + area_disk
        if total > 0:
            coef.CylinderCoef = area_cylinders / total
            coef.DiskCoef = 1 - coef.CylinderCoef
        return coef

    def find_cylinder_index(self, height):
        """Поиск индекса цилиндра по высоте"""
        result = FindingCylinder()
        result.diff = 0.0
        result.index = 0

        for i, z_coord in Wall.coordinateZMap.items():
            wall = vector[i]
            if isinstance(wall, Cylinder):
                if height < z_coord:
                    result.diff = wall.Height - (z_coord - height)
                    result.index = i
                    break
        return result


# ==================== Калькулятор трассировки ====================
class Calculate:
    """Основной класс для трассировки молекул"""

    def __init__(self):
        self.exitMolecules = 0
        self.generator = Generator()

    def intersection_search(self, new_coordinates, k):
        """Поиск пересечения с фигурой по индексу k"""
        if k >= len(vector):
            return

        wall = vector[k]
        if isinstance(wall, Disk):
            result = self.flight_molecule_disk(new_coordinates, k)
            new_coordinates.x = result.x
            new_coordinates.y = result.y
            new_coordinates.z = result.z
            new_coordinates.flag = result.flag
            new_coordinates.index = result.index

            if new_coordinates.flag == FOUND:
                disk = vector[new_coordinates.index]
                if isinstance(disk, Disk) and disk.portal:
                    new_coordinates.flag = EXIT
                    self.exitMolecules += 1
                    return
                self.generator.generator_monte_carlo_gvector(new_coordinates)

        elif isinstance(wall, Cylinder):
            result = self.flight_molecule_cylinder(new_coordinates, k)
            new_coordinates.x = result.x
            new_coordinates.y = result.y
            new_coordinates.z = result.z
            new_coordinates.flag = result.flag
            new_coordinates.index = result.index

            if new_coordinates.flag == FOUND:
                self.generator.generator_monte_carlo_gvector(new_coordinates)

    def iteration_for_cylinder(self, new_coordinates):
        """Итерация для цилиндра - поиск во всех направлениях"""
        break_condition = False
        count = 1

        while new_coordinates.flag == NOT_FOUND:
            if break_condition:
                break

            # Поиск вперед
            for k in range(new_coordinates.index, min(new_coordinates.index + count + 1, len(vector))):
                self.intersection_search(new_coordinates, k)
                if new_coordinates.flag in (EXIT, FOUND):
                    return

            # Поиск назад
            if new_coordinates.flag == NOT_FOUND:
                for k in range(new_coordinates.index, max(new_coordinates.index - count - 1, -1), -1):
                    self.intersection_search(new_coordinates, k)
                    if new_coordinates.flag in (EXIT, FOUND):
                        return

            count += 1
            if count == len(vector):
                break_condition = True

    def iteration_for_disk(self, new_coordinates):
        """Итерация для диска - поиск в одном направлении"""
        disk = vector[new_coordinates.index]
        if not isinstance(disk, Disk):
            return

        if disk.location:
            # Поиск вверх
            for i in range(new_coordinates.index + 1, len(vector)):
                self.intersection_search(new_coordinates, i)
                if new_coordinates.flag in (EXIT, FOUND):
                    return
        else:
            # Поиск вниз
            for i in range(new_coordinates.index - 1, -1, -1):
                self.intersection_search(new_coordinates, i)
                if new_coordinates.flag in (EXIT, FOUND):
                    return

    def iteration(self, new_coordinates, iteration):
        """Многократная итерация трассировки"""
        j = 0
        while j < iteration - 1:
            wall = vector[new_coordinates.index]
            if isinstance(wall, Disk):
                self.iteration_for_disk(new_coordinates)
                if new_coordinates.flag == EXIT:
                    return
                j += 1
                new_coordinates.flag = NOT_FOUND
            elif isinstance(wall, Cylinder):
                self.iteration_for_cylinder(new_coordinates)
                if new_coordinates.flag == EXIT:
                    return
                j += 1
                new_coordinates.flag = NOT_FOUND

    def flight_molecule_disk(self, coordinates, i):
        """Расчет пересечения с диском"""
        result = Coordinates()
        result.x = coordinates.x
        result.y = coordinates.y
        result.z = coordinates.z
        result.flag = coordinates.flag
        result.index = coordinates.index

        disk = vector[i]
        if not isinstance(disk, Disk):
            return result

        # Проверка на смежные фигуры
        if abs(coordinates.index - i) == 1:
            prev_wall = vector[coordinates.index]
            if isinstance(prev_wall, Cylinder) and prev_wall.radiusOutsideCylinder == disk.radiusInsideDisk:
                return result

        # Расчет точки пересечения
        if abs(coordinates.p3) < 1e-10:  # Защита от деления на ноль
            result.flag = NOT_FOUND
            return result

        t = (Wall.coordinateZMap[i] - coordinates.z) / coordinates.p3
        x0 = coordinates.x + coordinates.p1 * t
        y0 = coordinates.y + coordinates.p2 * t

        r = math.sqrt(x0 * x0 + y0 * y0)
        if r > disk.radiusInsideDisk and r < disk.radiusOutsideDisk:
            result.x = x0
            result.y = y0
            result.z = Wall.coordinateZMap[i]
            result.flag = FOUND
            result.index = i
        else:
            result.flag = NOT_FOUND

        return result

    def check_for_bound_condition(self, coordinates, cylinder):
        """Проверка граничных условий для цилиндра"""
        z_min = Wall.coordinateZMap[cylinder.index] - cylinder.Height
        z_max = Wall.coordinateZMap[cylinder.index]
        return (coordinates.z < z_min) or (coordinates.z > z_max)

    def flight_molecule_cylinder(self, coordinates, i):
        """Расчет пересечения с цилиндром"""
        result = Coordinates()
        result.x = coordinates.x
        result.y = coordinates.y
        result.z = coordinates.z
        result.flag = coordinates.flag
        result.index = coordinates.index

        cylinder = vector[i]
        if not isinstance(cylinder, Cylinder):
            return result

        # Проверка на смежные фигуры
        if abs(coordinates.index - i) == 1:
            prev_wall = vector[coordinates.index]
            if isinstance(prev_wall, Disk) and prev_wall.radiusInsideDisk == cylinder.radiusOutsideCylinder:
                return result

        # Решение квадратного уравнения
        A = coordinates.p1 * coordinates.p1 + coordinates.p2 * coordinates.p2
        if abs(A) < 1e-10:  # Защита от деления на ноль
            result.flag = NOT_FOUND
            return result

        B = 2 * (coordinates.x * coordinates.p1 + coordinates.y * coordinates.p2)
        C = coordinates.x * coordinates.x + coordinates.y * coordinates.y - cylinder.radiusOutsideCylinder * cylinder.radiusOutsideCylinder

        D = B * B - 4 * A * C

        if D > 0:
            t1 = (-B + math.sqrt(D)) / (2 * A)
            t2 = (-B - math.sqrt(D)) / (2 * A)

            point_begin = Coordinates()
            point_begin.x = coordinates.x + coordinates.p1 * t1
            point_begin.y = coordinates.y + coordinates.p2 * t1
            point_begin.z = coordinates.z + coordinates.p3 * t1

            point_end = Coordinates()
            point_end.x = coordinates.x + coordinates.p1 * t2
            point_end.y = coordinates.y + coordinates.p2 * t2
            point_end.z = coordinates.z + coordinates.p3 * t2

            # Проверка граничных условий
            point_begin.flag = NOT_FOUND if self.check_for_bound_condition(point_begin, cylinder) else FOUND
            point_end.flag = NOT_FOUND if self.check_for_bound_condition(point_end, cylinder) else FOUND

            if point_begin.flag == FOUND and abs(t1) > 1e-10:
                point_begin.index = i
                return point_begin

            if point_end.flag == FOUND and abs(t2) > 1e-10:
                point_end.index = i
                return point_end

        result.flag = NOT_FOUND
        return result

    def creating_portal(self, val2=0, flag=False):
        """Создание порталов (поверхностей вылета)"""
        if flag:
            disk = Disk(val2, 0)
            disk.portal = True
            vector.append(disk)
        else:
            if vector and isinstance(vector[-1], Cylinder):
                cylinder = vector[-1]
                disk = Disk(cylinder.radiusOutsideCylinder, 0)
                disk.portal = True
                vector.append(disk)
            elif vector and isinstance(vector[-1], Disk):
                disk = vector[-1]
                if isinstance(disk, Disk):
                    disk_portal = Disk(disk.radiusInsideDisk, 0)
                    disk_portal.portal = True
                    vector.append(disk_portal)

    def core(self, count_molecules, iteration):
        """Основной метод трассировки"""
        self.exitMolecules = 0
        self.creating_portal()

        coef = self.generator.distribution()

        # Трассировка молекул с цилиндров
        for i in range(int(count_molecules * coef.CylinderCoef)):
            rand_vals = self.generator.generator_monte_carlo_cylinder()
            new_coords = Coordinates()
            new_coords.set_from_random(rand_vals)

            self.iteration_for_cylinder(new_coords)
            if new_coords.flag == EXIT:
                continue
            elif new_coords.flag == FOUND:
                new_coords.flag = NOT_FOUND

            self.iteration(new_coords, iteration)

        # Трассировка молекул с дисков
        for i in range(int(count_molecules * coef.DiskCoef)):
            rand_vals = self.generator.generator_monte_carlo_disk()
            new_coords = Coordinates()
            new_coords.set_from_random(rand_vals)

            self.iteration_for_disk(new_coords)
            if new_coords.flag == EXIT:
                continue
            elif new_coords.flag == FOUND:
                new_coords.flag = NOT_FOUND

            self.iteration(new_coords, iteration)

        return self.exitMolecules


# ==================== Глобальные переменные ====================
vector = []  # Вектор всех фигур
stack = []  # Стек фигур
calcul = Calculate()


# ==================== Класс для связи с бэкендом (сигналы) ====================
class Backend(QObject):
    """Класс для связи с интерфейсом через сигналы"""
    figureCountChanged = pyqtSignal()
    simulationError = pyqtSignal(str)
    simulationFinished = pyqtSignal(float)

    def __init__(self):
        super().__init__()
        self.figure_count = 0

    def add_figure(self, figure_type, param1, param2):
        """Добавление фигуры с проверкой корректности геометрии"""
        global vector, stack

        # Валидация
        if param1 <= 0 or param2 <= 0:
            self.simulationError.emit("Значения должны быть положительными")
            return False

        if figure_type == "Диск" and param1 <= param2:
            self.simulationError.emit("Внешний радиус должен быть больше внутреннего")
            return False

        # Проверка корректности построения камеры
        if vector:  # Если есть уже добавленные фигуры
            last_figure = vector[-1]

            if figure_type == "Цилиндр":
                # Проверка: после цилиндра можно ставить цилиндр только если их радиусы совпадают
                if isinstance(last_figure, Cylinder):
                    if param2 != last_figure.radiusOutsideCylinder:
                        self.simulationError.emit(
                            "Ошибка: Радиус нового цилиндра должен быть равен "
                            f"радиусу предыдущего цилиндра ({last_figure.radiusOutsideCylinder:.3f} м)"
                        )
                        return False

                # Проверка: после диска можно ставить цилиндр только если его радиус
                # равен либо внешнему, либо внутреннему радиусу диска
                elif isinstance(last_figure, Disk):
                    if (param2 != last_figure.radiusInsideDisk and
                            param2 != last_figure.radiusOutsideDisk):
                        self.simulationError.emit(
                            "Ошибка: Радиус цилиндра должен быть равен либо "
                            f"внутреннему ({last_figure.radiusInsideDisk:.3f} м), "
                            f"либо внешнему ({last_figure.radiusOutsideDisk:.3f} м) радиусу диска"
                        )
                        return False

            elif figure_type == "Диск":
                # Проверка: после цилиндра можно ставить диск только если его внешний
                # или внутренний радиус равен радиусу цилиндра
                if isinstance(last_figure, Cylinder):
                    if (param1 != last_figure.radiusOutsideCylinder and
                            param2 != last_figure.radiusOutsideCylinder):
                        self.simulationError.emit(
                            "Ошибка: Внешний или внутренний радиус диска должен быть равен "
                            f"радиусу цилиндра ({last_figure.radiusOutsideCylinder:.3f} м)"
                        )
                        return False
                # Проверка: после диска можно ставить диск только если их радиусы согласованы
                elif isinstance(last_figure, Disk):
                    if (param1 != last_figure.radiusInsideDisk and
                            param1 != last_figure.radiusOutsideDisk and
                            param2 != last_figure.radiusInsideDisk and
                            param2 != last_figure.radiusOutsideDisk):
                        self.simulationError.emit(
                            "Ошибка: Радиусы диска должны соответствовать радиусам предыдущего диска "
                            f"(вн.{last_figure.radiusInsideDisk:.3f} / нар.{last_figure.radiusOutsideDisk:.3f} м)"
                        )
                        return False

        # Создание фигуры
        try:
            if figure_type == "Цилиндр":
                # Создаем портал в начале если нужно
                if not vector:
                    calcul.creating_portal(param2, True)

                cylinder = Cylinder(param2, param1)
                vector.append(cylinder)
                stack.append(cylinder)

            elif figure_type == "Диск":
                # Создаем портал в начале если нужно
                if not vector and param2 > 0:
                    calcul.creating_portal(param2, True)

                disk = Disk(param1, param2)

                # Определяем расположение диска
                if len(vector) == 0:
                    disk.location = True
                else:
                    prev = vector[-1]
                    if isinstance(prev, Cylinder) and prev.radiusOutsideCylinder == disk.radiusOutsideDisk:
                        disk.location = False
                    elif isinstance(prev, Disk):
                        # Для диска после диска определяем расположение по логике
                        if disk.radiusOutsideDisk == prev.radiusInsideDisk:
                            disk.location = True
                        else:
                            disk.location = False
                    else:
                        disk.location = True

                vector.append(disk)
                stack.append(disk)

            self.figure_count = len([w for w in vector if not (isinstance(w, Disk) and w.portal)])
            self.figureCountChanged.emit()
            return True

        except Exception as e:
            self.simulationError.emit(f"Ошибка создания фигуры: {str(e)}")
            return False

    def get_figure_info(self, index):
        """Получение информации о фигуре по индексу"""
        if 0 <= index < len(vector):
            wall = vector[index]
            if isinstance(wall, Disk) and wall.portal:
                return ("Портал", f"Портал (R={wall.radiusOutsideDisk:.2f} м)")
            elif isinstance(wall, Disk):
                return ("Диск", f"Диск (вн.{wall.radiusInsideDisk:.2f} / нар.{wall.radiusOutsideDisk:.2f} м)")
            elif isinstance(wall, Cylinder):
                return ("Цилиндр", f"Цилиндр (R={wall.radiusOutsideCylinder:.2f}, H={wall.Height:.2f} м)")
        return ("", "")

    def clear_all(self):
        """Очистка всех данных"""
        global vector, stack
        vector.clear()
        stack.clear()
        Wall.indexNumber = -1
        Wall.coordinateZ = 0
        Wall.coordinateZMap.clear()
        self.figure_count = 0
        self.figureCountChanged.emit()

    def calculate_conductance(self, molecules, iterations):
        """Запуск расчета проводимости"""
        global vector, calcul

        if not vector:
            self.simulationError.emit("Нет добавленных фигур")
            return 0.0

        try:
            # Создаем портал в конце если нужно
            if vector and isinstance(vector[-1], Cylinder):
                calcul.creating_portal(0, False)
            elif vector and isinstance(vector[-1], Disk):
                disk = vector[-1]
                if isinstance(disk, Disk) and not disk.portal:
                    calcul.creating_portal(0, False)

            # Запуск расчета
            exited = calcul.core(molecules, iterations)
            percentage = (exited / molecules) * 100.0

            self.simulationFinished.emit(percentage)
            return percentage

        except Exception as e:
            self.simulationError.emit(f"Ошибка расчета: {str(e)}")
            return 0.0


# ==================== Основной интерфейс ====================
class MainWindow(QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.backend = Backend()
        self.current_result = 0.0
        self.init_ui()
        self.connect_signals()

    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("Моделирование проводимости вакуумной камеры")
        self.setMinimumSize(1000, 700)
        self.setStyleSheet("background-color: #E0E0E0;")

        # Центральный виджет со стеком
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Стек панелей
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        # Создание экранов
        self.create_geometry_screen()
        self.create_params_screen()
        self.create_result_screen()

        # Диалог ошибок
        self.error_dialog = QMessageBox()
        self.error_dialog.setIcon(QMessageBox.Critical)
        self.error_dialog.setWindowTitle("Ошибка")

    def create_geometry_screen(self):
        """Экран 1: Построение геометрии"""
        screen = QWidget()
        screen.setStyleSheet("background-color: #E0E0E0;")
        layout = QVBoxLayout(screen)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        header = self.create_header("Построение геометрии камеры")
        layout.addWidget(header)

        # Количество элементов
        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("Количество элементов:"))
        self.figure_count_label = QLabel("0")
        self.figure_count_label.setStyleSheet("font-weight: bold;")
        count_layout.addWidget(self.figure_count_label)
        count_layout.addStretch()
        layout.addLayout(count_layout)

        # Выбор типа фигуры
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("Тип фигуры:"))
        self.figure_combo = QComboBox()
        self.figure_combo.addItems(["Цилиндр", "Диск"])
        self.figure_combo.currentIndexChanged.connect(self.on_figure_type_changed)
        type_layout.addWidget(self.figure_combo)
        type_layout.addStretch()
        layout.addLayout(type_layout)

        # Параметры 1
        param1_layout = QHBoxLayout()
        self.param1_label = QLabel("Высота (м):")
        self.param1_label.setMinimumWidth(120)
        self.param1_input = QDoubleSpinBox()
        self.param1_input.setRange(0.001, 1000.0)
        self.param1_input.setValue(1.0)
        self.param1_input.setDecimals(3)
        param1_layout.addWidget(self.param1_label)
        param1_layout.addWidget(self.param1_input)
        layout.addLayout(param1_layout)

        # Параметры 2
        param2_layout = QHBoxLayout()
        self.param2_label = QLabel("Радиус (м):")
        self.param2_label.setMinimumWidth(120)
        self.param2_input = QDoubleSpinBox()
        self.param2_input.setRange(0.001, 1000.0)
        self.param2_input.setValue(0.5)
        self.param2_input.setDecimals(3)
        param2_layout.addWidget(self.param2_label)
        param2_layout.addWidget(self.param2_input)
        layout.addLayout(param2_layout)

        # Кнопка добавления
        add_btn = QPushButton("Добавить элемент")
        add_btn.setStyleSheet(self.button_style("#1976D2"))
        add_btn.clicked.connect(self.on_add_figure)
        layout.addWidget(add_btn)

        # Кнопка перехода
        self.proceed_btn = QPushButton("Перейти к расчёту")
        self.proceed_btn.setStyleSheet(self.button_style("#0D47A1"))
        self.proceed_btn.setEnabled(False)
        self.proceed_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        layout.addWidget(self.proceed_btn)

        # Кнопка очистки
        clear_btn = QPushButton("Очистить всё")
        clear_btn.setStyleSheet(self.button_style("#9C27B0"))
        clear_btn.clicked.connect(self.on_clear_all)
        layout.addWidget(clear_btn)

        # Список фигур с иконками
        list_frame = QFrame()
        list_frame.setFrameShape(QFrame.StyledPanel)
        list_frame.setStyleSheet("background-color: #BBDEFB; border-radius: 5px;")
        list_layout = QVBoxLayout(list_frame)
        list_layout.addWidget(QLabel("Добавленные фигуры:"))

        # Кастомный список для отображения фигур с иконками
        self.geometry_list = QListWidget()
        self.geometry_list.setStyleSheet("""
            QListWidget {
                background-color: white;
                border: 1px solid #90CAF9;
                border-radius: 3px;
            }
            QListWidget::item {
                border-bottom: 1px solid #E0E0E0;
            }
            QListWidget::item:selected {
                background-color: #BBDEFB;
            }
        """)
        list_layout.addWidget(self.geometry_list)

        layout.addWidget(list_frame)

        self.stack.addWidget(screen)

    def create_params_screen(self):
        """Экран 2: Параметры моделирования"""
        screen = QWidget()
        screen.setStyleSheet("background-color: #E0E0E0;")
        layout = QVBoxLayout(screen)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        header = self.create_header("Параметры моделирования")
        layout.addWidget(header)

        # Количество молекул
        mol_layout = QHBoxLayout()
        mol_layout.addWidget(QLabel("Количество молекул:"))
        self.mol_input = QSpinBox()
        self.mol_input.setRange(1000, 1000000)
        self.mol_input.setValue(100000)
        self.mol_input.setSingleStep(1000)
        mol_layout.addWidget(self.mol_input)
        layout.addLayout(mol_layout)

        # Количество итераций
        iter_layout = QHBoxLayout()
        iter_layout.addWidget(QLabel("Макс. число итераций:"))
        self.iter_input = QSpinBox()
        self.iter_input.setRange(1, 100)
        self.iter_input.setValue(1)
        iter_layout.addWidget(self.iter_input)
        layout.addLayout(iter_layout)

        # Кнопка расчета
        calc_btn = QPushButton("Запустить расчёт")
        calc_btn.setStyleSheet(self.button_style("#1976D2"))
        calc_btn.clicked.connect(self.on_calculate)
        layout.addWidget(calc_btn)

        # Кнопка назад
        back_btn = QPushButton("Назад к геометрии")
        back_btn.setStyleSheet(self.button_style("#0D47A1"))
        back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        layout.addWidget(back_btn)

        layout.addStretch()

        self.stack.addWidget(screen)

    def create_result_screen(self):
        """Экран 3: Результаты"""
        screen = QWidget()
        screen.setStyleSheet("background-color: #E0E0E0;")
        layout = QVBoxLayout(screen)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        header = self.create_header("Результаты моделирования")
        layout.addWidget(header)

        layout.addWidget(QLabel("Проводимость камеры:"))

        # Результат
        self.result_label = QLabel("0.0000 %")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("font-size: 24pt; font-weight: bold; color: #0D47A1;")
        layout.addWidget(self.result_label)

        # Кнопка нового расчета
        new_btn = QPushButton("Новый расчёт")
        new_btn.setStyleSheet(self.button_style("#1976D2"))
        new_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        layout.addWidget(new_btn)

        # Кнопка выхода
        exit_btn = QPushButton("Выход")
        exit_btn.setStyleSheet(self.button_style("#0D47A1"))
        exit_btn.clicked.connect(self.close)
        layout.addWidget(exit_btn)

        layout.addStretch()

        self.stack.addWidget(screen)

    def create_header(self, text):
        """Создание заголовка экрана"""
        header = QFrame()
        header.setStyleSheet("background-color: #90CAF9; border-radius: 5px;")
        header.setFixedHeight(50)
        layout = QHBoxLayout(header)
        label = QLabel(text)
        label.setStyleSheet("font-size: 18pt; font-weight: bold; color: white;")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)
        return header

    def button_style(self, color):
        """Стиль для кнопок"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px;
                font-size: 12pt;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.lighten_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color)};
            }}
            QPushButton:disabled {{
                background-color: #BDBDBD;
            }}
        """

    def lighten_color(self, color):
        """Осветление цвета"""
        # Упрощенная версия
        return color

    def darken_color(self, color):
        """Затемнение цвета"""
        # Упрощенная версия
        return color

    def connect_signals(self):
        """Подключение сигналов бэкенда"""
        self.backend.figureCountChanged.connect(self.on_figure_count_changed)
        self.backend.simulationError.connect(self.show_error)
        self.backend.simulationFinished.connect(self.on_simulation_finished)

    def on_figure_type_changed(self, index):
        """Обработка смены типа фигуры"""
        if index == 0:  # Цилиндр
            self.param1_label.setText("Высота (м):")
            self.param2_label.setText("Радиус (м):")
        else:  # Диск
            self.param1_label.setText("Внешний радиус (м):")
            self.param2_label.setText("Внутренний радиус (м):")

    def on_add_figure(self):
        """Добавление фигуры с проверкой"""
        fig_type = self.figure_combo.currentText()
        param1 = self.param1_input.value()
        param2 = self.param2_input.value()

        success = self.backend.add_figure(fig_type, param1, param2)
        if success:
            # Получаем информацию о последней добавленной фигуре
            fig_type_name, description = self.backend.get_figure_info(len(vector) - 1)

            # Создаем кастомный элемент списка
            item = QListWidgetItem(self.geometry_list)
            item_widget = FigureListItem(fig_type_name, description)
            item.setSizeHint(item_widget.sizeHint())
            self.geometry_list.addItem(item)
            self.geometry_list.setItemWidget(item, item_widget)

            # Очищаем поля ввода для удобства
            self.param1_input.setValue(1.0 if fig_type == "Цилиндр" else 1.0)
            self.param2_input.setValue(0.5 if fig_type == "Цилиндр" else 0.3)

    def on_clear_all(self):
        """Очистка всех фигур"""
        self.backend.clear_all()
        self.geometry_list.clear()
        self.on_figure_count_changed()

    def on_figure_count_changed(self):
        """Обновление счетчика фигур"""
        self.figure_count_label.setText(str(self.backend.figure_count))
        self.proceed_btn.setEnabled(self.backend.figure_count > 0)

    def on_calculate(self):
        """Запуск расчета"""
        molecules = self.mol_input.value()
        iterations = self.iter_input.value()

        # Запускаем расчет в фоне
        QTimer.singleShot(100, lambda: self.do_calculation(molecules, iterations))

    def do_calculation(self, molecules, iterations):
        """Выполнение расчета"""
        result = self.backend.calculate_conductance(molecules, iterations)
        # Переключение на экран результатов произойдет через сигнал simulationFinished

    def on_simulation_finished(self, result):
        """Завершение расчета"""
        self.current_result = result
        self.result_label.setText(f"{result:.4f} %")
        self.stack.setCurrentIndex(2)

    def show_error(self, message):
        """Показ ошибки"""
        self.error_dialog.setText(message)
        self.error_dialog.exec_()


# ==================== Запуск приложения ====================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Установка шрифта по умолчанию
    font = QFont("Arial", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())