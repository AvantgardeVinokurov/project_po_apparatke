import sys
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from itertools import product

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QToolBar, QPushButton, QTreeWidget, 
                             QTreeWidgetItem, QDockWidget, QFileDialog, QMessageBox,
                             QLabel, QSpinBox, QDialog, QDialogButtonBox, QFormLayout,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt, QPointF, QRectF, QTimer, QPoint
from PyQt6.QtGui import QPen, QBrush, QColor, QPainter, QPainterPath, QFont


# ==================== DATA CLASSES ====================
@dataclass
class BoundingBox:
    x: float
    y: float
    width: float
    height: float
    
    def contains(self, x: float, y: float) -> bool:
        return (self.x <= x <= self.x + self.width and 
                self.y <= y <= self.y + self.height)


# ==================== BASE CLASSES ====================
class CircuitElement(ABC):
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.rotation = 0
        self.label = ""
        self.bounding_box = BoundingBox(x - 25, y - 25, 50, 50)
        
    @abstractmethod
    def compute_output(self) -> Optional[bool]:
        pass
        
    @abstractmethod
    def draw(self, painter: QPainter) -> None:
        pass
    
    def update_bounding_box(self):
        self.bounding_box.x = self.x - 25
        self.bounding_box.y = self.y - 25
        
    @abstractmethod
    def get_input_positions(self) -> List[tuple]:
        pass
        
    @abstractmethod
    def get_output_positions(self) -> List[tuple]:
        pass


class LogicGate(CircuitElement):
    def __init__(self, x: float, y: float, num_inputs: int = 2):
        super().__init__(x, y)
        self.num_inputs = num_inputs
        self.input_states = [False] * num_inputs
        self.output = False
        
    def get_input_positions(self) -> List[tuple]:
        spacing = 40 / (self.num_inputs + 1)
        return [(self.x - 25, self.y - 20 + spacing * (i + 1)) for i in range(self.num_inputs)]
    
    def get_output_positions(self) -> List[tuple]:
        return [(self.x + 25, self.y)]


# ==================== LOGIC GATES ====================
class GateAND(LogicGate):
    def compute_output(self) -> bool:
        self.output = all(self.input_states)
        return self.output
        
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(QColor(240, 240, 240)))
        
        path = QPainterPath()
        path.moveTo(self.x - 25, self.y - 20)
        path.lineTo(self.x - 5, self.y - 20)
        path.arcTo(self.x - 5, self.y - 20, 40, 40, 90, -180)
        path.lineTo(self.x - 25, self.y + 20)
        path.closeSubpath()
        painter.drawPath(path)
        
        for pos in self.get_input_positions():
            painter.setBrush(QBrush(QColor(100, 100, 100)))
            painter.drawEllipse(QPointF(pos[0], pos[1]), 3, 3)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)
        
        if self.label:
            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.drawText(int(self.x - 20), int(self.y + 35), self.label)


class GateOR(LogicGate):
    def compute_output(self) -> bool:
        self.output = any(self.input_states)
        return self.output
    
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(QColor(240, 240, 240)))
        
        path = QPainterPath()
        path.moveTo(self.x - 25, self.y - 20)
        path.quadTo(self.x - 10, self.y - 20, self.x, self.y - 20)
        path.quadTo(self.x + 15, self.y - 10, self.x + 25, self.y)
        path.quadTo(self.x + 15, self.y + 10, self.x, self.y + 20)
        path.quadTo(self.x - 10, self.y + 20, self.x - 25, self.y + 20)
        path.quadTo(self.x - 15, self.y, self.x - 25, self.y - 20)
        painter.drawPath(path)
        
        for pos in self.get_input_positions():
            painter.setBrush(QBrush(QColor(100, 100, 100)))
            painter.drawEllipse(QPointF(pos[0], pos[1]), 3, 3)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)
        
        if self.label:
            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.drawText(int(self.x - 20), int(self.y + 35), self.label)


class GateNOT(LogicGate):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, num_inputs=1)
    
    def compute_output(self) -> bool:
        self.output = not self.input_states[0]
        return self.output
    
    def get_input_positions(self) -> List[tuple]:
        return [(self.x - 25, self.y)]
    
    def get_output_positions(self) -> List[tuple]:
        return [(self.x + 28, self.y)]
    
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(QColor(240, 240, 240)))
        
        path = QPainterPath()
        path.moveTo(self.x - 25, self.y - 20)
        path.lineTo(self.x + 15, self.y)
        path.lineTo(self.x - 25, self.y + 20)
        path.closeSubpath()
        painter.drawPath(path)
        
        painter.drawEllipse(QPointF(self.x + 20, self.y), 5, 5)
        
        in_pos = self.get_input_positions()[0]
        painter.setBrush(QBrush(QColor(100, 100, 100)))
        painter.drawEllipse(QPointF(in_pos[0], in_pos[1]), 3, 3)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)
        
        if self.label:
            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.drawText(int(self.x - 20), int(self.y + 35), self.label)


class GateXOR(LogicGate):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, num_inputs=2)
    
    def compute_output(self) -> bool:
        self.output = self.input_states[0] != self.input_states[1]
        return self.output
    
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(QColor(240, 240, 240)))
        
        path = QPainterPath()
        path.moveTo(self.x - 25, self.y - 20)
        path.quadTo(self.x - 10, self.y - 20, self.x, self.y - 20)
        path.quadTo(self.x + 15, self.y - 10, self.x + 25, self.y)
        path.quadTo(self.x + 15, self.y + 10, self.x, self.y + 20)
        path.quadTo(self.x - 10, self.y + 20, self.x - 25, self.y + 20)
        path.quadTo(self.x - 15, self.y, self.x - 25, self.y - 20)
        painter.drawPath(path)
        
        painter.setPen(QPen(Qt.GlobalColor.black, 1))
        path2 = QPainterPath()
        path2.moveTo(self.x - 28, self.y - 20)
        path2.quadTo(self.x - 18, self.y, self.x - 28, self.y + 20)
        painter.drawPath(path2)
        
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        for pos in self.get_input_positions():
            painter.setBrush(QBrush(QColor(100, 100, 100)))
            painter.drawEllipse(QPointF(pos[0], pos[1]), 3, 3)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)
        
        if self.label:
            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.drawText(int(self.x - 20), int(self.y + 35), self.label)


class GateNAND(LogicGate):
    def compute_output(self) -> bool:
        self.output = not all(self.input_states)
        return self.output
    
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(QColor(240, 240, 240)))
        
        path = QPainterPath()
        path.moveTo(self.x - 25, self.y - 20)
        path.lineTo(self.x - 5, self.y - 20)
        path.arcTo(self.x - 5, self.y - 20, 35, 40, 90, -180)
        path.lineTo(self.x - 25, self.y + 20)
        path.closeSubpath()
        painter.drawPath(path)
        
        painter.drawEllipse(QPointF(self.x + 20, self.y), 5, 5)
        
        for pos in self.get_input_positions():
            painter.setBrush(QBrush(QColor(100, 100, 100)))
            painter.drawEllipse(QPointF(pos[0], pos[1]), 3, 3)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)


class GateNOR(LogicGate):
    def compute_output(self) -> bool:
        self.output = not any(self.input_states)
        return self.output
    
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.setBrush(QBrush(QColor(240, 240, 240)))
        
        path = QPainterPath()
        path.moveTo(self.x - 25, self.y - 20)
        path.quadTo(self.x - 10, self.y - 20, self.x, self.y - 20)
        path.quadTo(self.x + 15, self.y - 10, self.x + 20, self.y)
        path.quadTo(self.x + 15, self.y + 10, self.x, self.y + 20)
        path.quadTo(self.x - 10, self.y + 20, self.x - 25, self.y + 20)
        path.quadTo(self.x - 15, self.y, self.x - 25, self.y - 20)
        painter.drawPath(path)
        
        painter.drawEllipse(QPointF(self.x + 20, self.y), 5, 5)
        
        for pos in self.get_input_positions():
            painter.setBrush(QBrush(QColor(100, 100, 100)))
            painter.drawEllipse(QPointF(pos[0], pos[1]), 3, 3)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)


# ==================== INPUT/OUTPUT ELEMENTS ====================
class InputSwitch(CircuitElement):
    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.state = False
        self.output = False
        
    def compute_output(self) -> bool:
        self.output = self.state
        return self.output
        
    def toggle(self):
        self.state = not self.state
        self.output = self.state
    
    def get_input_positions(self) -> List[tuple]:
        return []
    
    def get_output_positions(self) -> List[tuple]:
        return [(self.x + 20, self.y)]
        
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        color = QColor(0, 200, 0) if self.state else QColor(150, 150, 150)
        painter.setBrush(QBrush(color))
        painter.drawRect(int(self.x - 15), int(self.y - 15), 30, 30)
        
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        font = QFont("Arial", 10, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRectF(self.x - 15, self.y - 15, 30, 30), 
                        Qt.AlignmentFlag.AlignCenter, "IN")
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)


class LED(CircuitElement):
    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.input_state = False
        
    def compute_output(self) -> bool:
        return self.input_state
    
    def get_input_positions(self) -> List[tuple]:
        return [(self.x - 20, self.y)]
    
    def get_output_positions(self) -> List[tuple]:
        return []
        
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        color = QColor(255, 50, 50) if self.input_state else QColor(100, 100, 100)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(int(self.x - 12), int(self.y - 12), 24, 24)
        
        in_pos = self.get_input_positions()[0]
        painter.setBrush(QBrush(QColor(100, 100, 100)))
        painter.drawEllipse(QPointF(in_pos[0], in_pos[1]), 3, 3)


class ClockGen(CircuitElement):
    def __init__(self, x: float, y: float, frequency: float = 1.0):
        super().__init__(x, y)
        self.output = False
        self.frequency = frequency
        
    def compute_output(self) -> bool:
        return self.output
    
    def toggle(self):
        self.output = not self.output
    
    def get_input_positions(self) -> List[tuple]:
        return []
    
    def get_output_positions(self) -> List[tuple]:
        return [(self.x + 20, self.y)]
        
    def draw(self, painter: QPainter):
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        color = QColor(255, 200, 0) if self.output else QColor(150, 150, 100)
        painter.setBrush(QBrush(color))
        painter.drawRect(int(self.x - 15), int(self.y - 15), 30, 30)
        
        painter.setPen(QPen(Qt.GlobalColor.black, 1))
        path = QPainterPath()
        path.moveTo(self.x - 10, self.y + 5)
        path.lineTo(self.x - 5, self.y + 5)
        path.lineTo(self.x - 5, self.y - 5)
        path.lineTo(self.x, self.y - 5)
        path.lineTo(self.x, self.y + 5)
        path.lineTo(self.x + 5, self.y + 5)
        path.lineTo(self.x + 5, self.y - 5)
        path.lineTo(self.x + 10, self.y - 5)
        painter.drawPath(path)
        
        out_pos = self.get_output_positions()[0]
        color = QColor(255, 0, 0) if self.output else QColor(0, 0, 255)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(QPointF(out_pos[0], out_pos[1]), 4, 4)


# ==================== WIRE ====================
class Wire:
    def __init__(self, start_element: CircuitElement, start_pin: int, 
                 end_element: CircuitElement, end_pin: int):
        self.start_element = start_element
        self.start_pin = start_pin
        self.end_element = end_element
        self.end_pin = end_pin
        self.state = False
        
    def get_start_pos(self) -> tuple:
        positions = self.start_element.get_output_positions()
        if self.start_pin < len(positions):
            return positions[self.start_pin]
        return (self.start_element.x, self.start_element.y)
        
    def get_end_pos(self) -> tuple:
        positions = self.end_element.get_input_positions()
        if self.end_pin < len(positions):
            return positions[self.end_pin]
        return (self.end_element.x, self.end_element.y)
        
    def draw(self, painter: QPainter):
        start_pos = self.get_start_pos()
        end_pos = self.get_end_pos()
        
        color = QColor(255, 0, 0) if self.state else QColor(0, 0, 255)
        pen = QPen(color, 3)
        painter.setPen(pen)
        painter.drawLine(int(start_pos[0]), int(start_pos[1]), 
                        int(end_pos[0]), int(end_pos[1]))


# ==================== CIRCUIT ====================
class Circuit:
    def __init__(self):
        self.elements: List[CircuitElement] = []
        self.wires: List[Wire] = []
    
    def add_element(self, element: CircuitElement):
        self.elements.append(element)
    
    def remove_element(self, element: CircuitElement):
        if element in self.elements:
            self.elements.remove(element)
            # ИСПРАВЛЕНИЕ: правильно удаляем провода
            self.wires = [w for w in self.wires 
                         if w.start_element != element and w.end_element != element]
    
    def add_wire(self, wire: Wire):
        self.wires.append(wire)
    
    def find_element_at(self, x: float, y: float) -> Optional[CircuitElement]:
        for element in reversed(self.elements):
            if element.bounding_box.contains(x, y):
                return element
        return None
    
    def get_input_switches(self) -> List[InputSwitch]:
        return [e for e in self.elements if isinstance(e, InputSwitch)]
    
    def get_output_leds(self) -> List[LED]:
        return [e for e in self.elements if isinstance(e, LED)]


# ==================== SIMULATION ENGINE ====================
class SimulationEngine:
    def __init__(self, circuit: Circuit):
        self.circuit = circuit
        self.is_running = False
        
    def start(self):
        self.is_running = True
        
    def stop(self):
        self.is_running = False
        
    def propagate_signals(self):
        # ИСПРАВЛЕНИЕ: сбрасываем все входы перед распространением
        for element in self.circuit.elements:
            if hasattr(element, 'input_states'):
                element.input_states = [False] * element.num_inputs
            elif hasattr(element, 'input_state'):
                element.input_state = False
        
        # Обновляем выходы источников (InputSwitch, ClockGen)
        for element in self.circuit.elements:
            if isinstance(element, (InputSwitch, ClockGen)):
                element.compute_output()
        
        # Распространяем сигналы через провода
        for wire in self.circuit.wires:
            if hasattr(wire.start_element, 'output'):
                wire.state = wire.start_element.output
                
                if hasattr(wire.end_element, 'input_states'):
                    if wire.end_pin < len(wire.end_element.input_states):
                        wire.end_element.input_states[wire.end_pin] = wire.state
                elif hasattr(wire.end_element, 'input_state'):
                    wire.end_element.input_state = wire.state
        
        # Вычисляем выходы логических элементов
        for element in self.circuit.elements:
            if isinstance(element, LogicGate):
                element.compute_output()
            elif isinstance(element, LED):
                element.compute_output()


# ==================== TRUTH TABLE DIALOG ====================
class TruthTableDialog(QDialog):
    def __init__(self, circuit: Circuit, parent=None):
        super().__init__(parent)
        self.circuit = circuit
        self.setWindowTitle("Таблица истинности")
        self.setMinimumSize(600, 400)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        info_label = QLabel("Таблица истинности для текущей схемы:")
        layout.addWidget(info_label)
        
        self.table = QTableWidget()
        self.generate_truth_table()
        layout.addWidget(self.table)
        
        btn_close = QPushButton("Закрыть")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)
        
    def generate_truth_table(self):
        inputs = self.circuit.get_input_switches()
        outputs = self.circuit.get_output_leds()
        
        if not inputs:
            self.table.setRowCount(1)
            self.table.setColumnCount(1)
            self.table.setItem(0, 0, QTableWidgetItem("Нет входов в схеме"))
            return
        
        if not outputs:
            self.table.setRowCount(1)
            self.table.setColumnCount(1)
            self.table.setItem(0, 0, QTableWidgetItem("Нет выходов в схеме"))
            return
        
        num_inputs = len(inputs)
        num_outputs = len(outputs)
        num_combinations = 2 ** num_inputs
        
        self.table.setRowCount(num_combinations)
        self.table.setColumnCount(num_inputs + num_outputs)
        
        headers = []
        for i in range(num_inputs):
            headers.append(f"Вход {i+1}")
        for i in range(num_outputs):
            headers.append(f"Выход {i+1}")
        self.table.setHorizontalHeaderLabels(headers)
        
        original_states = [inp.state for inp in inputs]
        
        for row, combination in enumerate(product([False, True], repeat=num_inputs)):
            for i, state in enumerate(combination):
                inputs[i].state = state
                inputs[i].output = state
                
                item = QTableWidgetItem("1" if state else "0")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if state:
                    item.setBackground(QColor(200, 255, 200))
                self.table.setItem(row, i, item)
            
            sim_engine = SimulationEngine(self.circuit)
            for _ in range(10):
                sim_engine.propagate_signals()
            
            for i, output in enumerate(outputs):
                state = output.input_state
                item = QTableWidgetItem("1" if state else "0")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if state:
                    item.setBackground(QColor(255, 200, 200))
                self.table.setItem(row, num_inputs + i, item)
        
        for i, state in enumerate(original_states):
            inputs[i].state = state
            inputs[i].output = state
        
        self.table.resizeColumnsToContents()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)


# ==================== CANVAS ====================
class CircuitCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.circuit = Circuit()
        self.grid_size = 20
        self.show_grid = True
        self.selected_element: Optional[CircuitElement] = None
        self.dragging = False
        self.drag_start_pos: Optional[QPoint] = None
        
        self.wire_mode = False
        self.wire_start_element: Optional[CircuitElement] = None
        self.wire_start_pin = 0
        
        self.delete_wire_mode = False
        
        self.setMinimumSize(800, 600)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        painter.fillRect(self.rect(), QColor(250, 250, 250))
        
        if self.show_grid:
            self.draw_grid(painter)
            
        for wire in self.circuit.wires:
            wire.draw(painter)
            
        for element in self.circuit.elements:
            element.draw(painter)
            
            if element == self.selected_element:
                painter.setPen(QPen(QColor(255, 165, 0), 2, Qt.PenStyle.DashLine))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                bbox = element.bounding_box
                painter.drawRect(int(bbox.x), int(bbox.y), 
                               int(bbox.width), int(bbox.height))
            
    def draw_grid(self, painter: QPainter):
        painter.setPen(QPen(QColor(220, 220, 220), 1))
        for x in range(0, self.width(), self.grid_size):
            painter.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), self.grid_size):
            painter.drawLine(0, y, self.width(), y)
            
    def mousePressEvent(self, event):
        pos = event.pos()
        clicked_element = self.circuit.find_element_at(pos.x(), pos.y())
        
        if event.button() == Qt.MouseButton.LeftButton:
            if self.delete_wire_mode:
                self.delete_wire_at_position(pos)
            elif self.wire_mode:
                self.handle_wire_click(clicked_element, pos)
            elif clicked_element:
                self.selected_element = clicked_element
                self.dragging = True
                self.drag_start_pos = pos
                
                if isinstance(clicked_element, InputSwitch):
                    clicked_element.toggle()
                
                self.update()
            else:
                self.selected_element = None
                self.update()
    
    def delete_wire_at_position(self, pos):
        """Удалить провод в указанной позиции"""
        wire_to_delete = None
        
        for wire in self.circuit.wires:
            start = wire.get_start_pos()
            end = wire.get_end_pos()
            
            if self.point_near_line(pos.x(), pos.y(), 
                                   start[0], start[1], end[0], end[1], 10):
                wire_to_delete = wire
                break
        
        if wire_to_delete:
            self.circuit.wires.remove(wire_to_delete)
            self.update()
            main_window = self.window()
            if hasattr(main_window, 'statusBar'):
                main_window.statusBar().showMessage("Провод удален. Кликните на другой провод или нажмите ESC.")
    
    def point_near_line(self, px, py, x1, y1, x2, y2, threshold):
        """Проверить, находится ли точка рядом с линией"""
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return False
        
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        nearest_x = x1 + t * dx
        nearest_y = y1 + t * dy
        
        dist = ((px - nearest_x) ** 2 + (py - nearest_y) ** 2) ** 0.5
        return dist < threshold
    
    def keyPressEvent(self, event):
        """Обработка нажатий клавиш"""
        if event.key() == Qt.Key.Key_Escape:
            if self.delete_wire_mode:
                self.delete_wire_mode = False
                self.setCursor(Qt.CursorShape.ArrowCursor)
                main_window = self.window()
                if hasattr(main_window, 'statusBar'):
                    main_window.statusBar().showMessage("Режим удаления проводов отключен")
            elif self.wire_mode:
                self.wire_mode = False
                self.wire_start_element = None
                main_window = self.window()
                if hasattr(main_window, 'statusBar'):
                    main_window.statusBar().showMessage("Режим провода отключен")
                
    def handle_wire_click(self, element: Optional[CircuitElement], click_pos: QPoint):
        """ИСПРАВЛЕНИЕ: подключение к ближайшему входу"""
        if element is None:
            return
            
        if self.wire_start_element is None:
            # Начало провода - выбираем выходной элемент
            if len(element.get_output_positions()) > 0:
                self.wire_start_element = element
                self.wire_start_pin = 0
                main_window = self.window()
                if hasattr(main_window, 'statusBar'):
                    main_window.statusBar().showMessage("Выбран выход. Теперь кликните на вход элемента.")
        else:
            # Конец провода - находим ближайший вход
            input_positions = element.get_input_positions()
            if len(input_positions) > 0:
                # Находим ближайший вход к точке клика
                closest_pin = 0
                min_distance = float('inf')
                
                for i, pos in enumerate(input_positions):
                    distance = ((pos[0] - click_pos.x()) ** 2 + 
                               (pos[1] - click_pos.y()) ** 2) ** 0.5
                    if distance < min_distance:
                        min_distance = distance
                        closest_pin = i
                
                # ИСПРАВЛЕНИЕ: проверяем, не занят ли уже этот вход
                input_occupied = False
                for wire in self.circuit.wires:
                    if wire.end_element == element and wire.end_pin == closest_pin:
                        input_occupied = True
                        break
                
                if input_occupied:
                    main_window = self.window()
                    if hasattr(main_window, 'statusBar'):
                        main_window.statusBar().showMessage(f"Вход {closest_pin + 1} уже занят! Выберите другой вход.")
                    return
                
                # Создаем провод
                wire = Wire(self.wire_start_element, self.wire_start_pin,
                           element, closest_pin)
                self.circuit.add_wire(wire)
                self.wire_start_element = None
                
                main_window = self.window()
                if hasattr(main_window, 'statusBar'):
                    main_window.statusBar().showMessage(f"Провод подключен к входу {closest_pin + 1}")
                
                self.update()
            
    def mouseMoveEvent(self, event):
        if self.dragging and self.selected_element:
            delta = event.pos() - self.drag_start_pos
            self.selected_element.x += delta.x()
            self.selected_element.y += delta.y()
            self.selected_element.update_bounding_box()
            self.drag_start_pos = event.pos()
            self.update()
            
    def mouseReleaseEvent(self, event):
        self.dragging = False


# ==================== MAIN WINDOW ====================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.simulation = SimulationEngine(None)
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("LogicCircuit Simulator")
        self.setGeometry(100, 100, 1400, 900)
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)
        
        self.create_palette()
        layout.addWidget(self.palette)
        
        self.canvas = CircuitCanvas(self)
        self.simulation.circuit = self.canvas.circuit
        layout.addWidget(self.canvas, stretch=1)
        
        self.create_toolbar()
        
        self.statusBar().showMessage("Готов к работе")
        
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_loop)
        self.update_timer.start(100)
        
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.toggle_clocks)
        
    def create_palette(self):
        self.palette = QTreeWidget()
        self.palette.setHeaderLabel("Элементы")
        self.palette.setMaximumWidth(220)
        
        gates = QTreeWidgetItem(self.palette, ["Логические вентили"])
        QTreeWidgetItem(gates, ["AND"])
        QTreeWidgetItem(gates, ["OR"])
        QTreeWidgetItem(gates, ["NOT"])
        QTreeWidgetItem(gates, ["XOR"])
        QTreeWidgetItem(gates, ["NAND"])
        QTreeWidgetItem(gates, ["NOR"])
        
        io = QTreeWidgetItem(self.palette, ["Входы/Выходы"])
        QTreeWidgetItem(io, ["Переключатель"])
        QTreeWidgetItem(io, ["Светодиод"])
        QTreeWidgetItem(io, ["Генератор"])
        
        self.palette.expandAll()
        self.palette.itemDoubleClicked.connect(self.add_element)
        
    def create_toolbar(self):
        toolbar = QToolBar("Инструменты")
        self.addToolBar(toolbar)
        
        btn_new = QPushButton("📄 Новая")
        btn_new.clicked.connect(self.new_circuit)
        toolbar.addWidget(btn_new)
        
        btn_save = QPushButton("💾 Сохранить")
        btn_save.clicked.connect(self.save_circuit)
        toolbar.addWidget(btn_save)
        
        btn_load = QPushButton("📂 Загрузить")
        btn_load.clicked.connect(self.load_circuit)
        toolbar.addWidget(btn_load)
        
        toolbar.addSeparator()
        
        self.btn_simulate = QPushButton("▶ Запуск")
        self.btn_simulate.clicked.connect(self.toggle_simulation)
        toolbar.addWidget(self.btn_simulate)
        
        btn_step = QPushButton("↷ Шаг")
        btn_step.clicked.connect(self.step_simulation)
        toolbar.addWidget(btn_step)
        
        toolbar.addSeparator()
        
        self.btn_wire = QPushButton("🔌 Провод")
        self.btn_wire.setCheckable(True)
        self.btn_wire.clicked.connect(self.toggle_wire_mode)
        toolbar.addWidget(self.btn_wire)
        
        btn_delete = QPushButton("🗑 Удалить")
        btn_delete.clicked.connect(self.delete_selected)
        toolbar.addWidget(btn_delete)
        
        btn_delete_wire = QPushButton("✂️ Удалить провод")
        btn_delete_wire.clicked.connect(self.delete_wire_mode)
        toolbar.addWidget(btn_delete_wire)
        
        toolbar.addSeparator()
        
        btn_truth_table = QPushButton("📊 Таблица истинности")
        btn_truth_table.clicked.connect(self.show_truth_table)
        toolbar.addWidget(btn_truth_table)
        
    def add_element(self, item, column):
        text = item.text(0)
        
        x, y = 400, 300
        
        element = None
        if text == "AND":
            element = GateAND(x, y)
        elif text == "OR":
            element = GateOR(x, y)
        elif text == "NOT":
            element = GateNOT(x, y)
        elif text == "XOR":
            element = GateXOR(x, y)
        elif text == "NAND":
            element = GateNAND(x, y)
        elif text == "NOR":
            element = GateNOR(x, y)
        elif text == "Переключатель":
            element = InputSwitch(x, y)
        elif text == "Светодиод":
            element = LED(x, y)
        elif text == "Генератор":
            element = ClockGen(x, y)
        
        if element:
            self.canvas.circuit.add_element(element)
            self.canvas.update()
            self.statusBar().showMessage(f"Добавлен элемент: {text}")
    
    def toggle_wire_mode(self):
        self.canvas.wire_mode = self.btn_wire.isChecked()
        if self.canvas.wire_mode:
            self.canvas.delete_wire_mode = False
            self.canvas.setCursor(Qt.CursorShape.ArrowCursor)
            self.statusBar().showMessage("Режим провода: Кликните на выход элемента, затем на вход другого")
            self.btn_wire.setStyleSheet("background-color: #90EE90;")
        else:
            self.canvas.wire_start_element = None
            self.statusBar().showMessage("Режим провода отключен")
            self.btn_wire.setStyleSheet("")
    
    def delete_selected(self):
        if self.canvas.selected_element:
            self.canvas.circuit.remove_element(self.canvas.selected_element)
            self.canvas.selected_element = None
            self.canvas.update()
            self.statusBar().showMessage("Элемент удален")
    
    def toggle_simulation(self):
        if self.simulation.is_running:
            self.simulation.stop()
            self.clock_timer.stop()
            self.btn_simulate.setText("▶ Запуск")
            self.btn_simulate.setStyleSheet("")
            self.statusBar().showMessage("Симуляция остановлена")
        else:
            self.simulation.start()
            self.clock_timer.start(500)
            self.btn_simulate.setText("⏸ Стоп")
            self.btn_simulate.setStyleSheet("background-color: #FFB6C1;")
            self.statusBar().showMessage("Симуляция запущена")
    
    def step_simulation(self):
        self.simulation.propagate_signals()
        self.canvas.update()
        self.statusBar().showMessage("Выполнен один шаг симуляции")
    
    def toggle_clocks(self):
        if self.simulation.is_running:
            for element in self.canvas.circuit.elements:
                if isinstance(element, ClockGen):
                    element.toggle()
    
    def show_truth_table(self):
        dialog = TruthTableDialog(self.canvas.circuit, self)
        dialog.exec()
    
    def delete_wire_mode(self):
        self.canvas.delete_wire_mode = True
        self.canvas.wire_mode = False
        self.btn_wire.setChecked(False)
        self.btn_wire.setStyleSheet("")
        self.statusBar().showMessage("Режим удаления проводов: Кликните на провод для удаления. Нажмите ESC для выхода.")
        self.canvas.setCursor(Qt.CursorShape.CrossCursor)
    
    def update_loop(self):
        if self.simulation.is_running:
            self.simulation.propagate_signals()
            self.canvas.update()
    
    def new_circuit(self):
        reply = QMessageBox.question(self, 'Новая схема', 
                                     'Создать новую схему? Несохраненные данные будут потеряны.',
                                     QMessageBox.StandardButton.Yes | 
                                     QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.canvas.circuit = Circuit()
            self.simulation.circuit = self.canvas.circuit
            self.canvas.selected_element = None
            self.canvas.wire_start_element = None
            self.canvas.update()
            self.statusBar().showMessage("Создана новая схема")
    
    def save_circuit(self):
        filename, _ = QFileDialog.getSaveFileName(
            self, "Сохранить схему", "", "JSON Files (*.json)")
        
        if filename:
            try:
                data = self.circuit_to_dict()
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                self.statusBar().showMessage(f"Схема сохранена: {filename}")
                QMessageBox.information(self, "Успех", f"Схема сохранена в {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка сохранения: {str(e)}")
    
    def load_circuit(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Загрузить схему", "", "JSON Files (*.json)")
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.dict_to_circuit(data)
                self.canvas.update()
                self.statusBar().showMessage(f"Схема загружена: {filename}")
                QMessageBox.information(self, "Успех", f"Схема загружена из {filename}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки: {str(e)}")
    
    def circuit_to_dict(self) -> Dict[str, Any]:
        data = {"elements": [], "wires": []}
        
        element_to_id = {}
        for i, element in enumerate(self.canvas.circuit.elements):
            element_to_id[element] = i
            
            element_data = {
                "id": i,
                "type": type(element).__name__,
                "x": element.x,
                "y": element.y,
                "rotation": element.rotation,
                "label": element.label
            }
            
            if hasattr(element, 'num_inputs'):
                element_data['num_inputs'] = element.num_inputs
            if hasattr(element, 'state'):
                element_data['state'] = element.state
            if hasattr(element, 'frequency'):
                element_data['frequency'] = element.frequency
                
            data["elements"].append(element_data)
        
        for wire in self.canvas.circuit.wires:
            wire_data = {
                "start_id": element_to_id.get(wire.start_element),
                "start_pin": wire.start_pin,
                "end_id": element_to_id.get(wire.end_element),
                "end_pin": wire.end_pin
            }
            data["wires"].append(wire_data)
        
        return data
    
    def dict_to_circuit(self, data: Dict[str, Any]):
        self.canvas.circuit = Circuit()
        self.simulation.circuit = self.canvas.circuit
        
        id_to_element = {}
        
        for elem_data in data.get("elements", []):
            elem_type = elem_data["type"]
            x = elem_data["x"]
            y = elem_data["y"]
            
            element = None
            if elem_type == "GateAND":
                element = GateAND(x, y, elem_data.get('num_inputs', 2))
            elif elem_type == "GateOR":
                element = GateOR(x, y, elem_data.get('num_inputs', 2))
            elif elem_type == "GateNOT":
                element = GateNOT(x, y)
            elif elem_type == "GateXOR":
                element = GateXOR(x, y)
            elif elem_type == "GateNAND":
                element = GateNAND(x, y, elem_data.get('num_inputs', 2))
            elif elem_type == "GateNOR":
                element = GateNOR(x, y, elem_data.get('num_inputs', 2))
            elif elem_type == "InputSwitch":
                element = InputSwitch(x, y)
                if 'state' in elem_data:
                    element.state = elem_data['state']
            elif elem_type == "LED":
                element = LED(x, y)
            elif elem_type == "ClockGen":
                element = ClockGen(x, y, elem_data.get('frequency', 1.0))
            
            if element:
                element.rotation = elem_data.get('rotation', 0)
                element.label = elem_data.get('label', '')
                self.canvas.circuit.add_element(element)
                id_to_element[elem_data["id"]] = element
        
        for wire_data in data.get("wires", []):
            start_elem = id_to_element.get(wire_data["start_id"])
            end_elem = id_to_element.get(wire_data["end_id"])
            if start_elem and end_elem:
                wire = Wire(start_elem, wire_data["start_pin"],
                           end_elem, wire_data["end_pin"])
                self.canvas.circuit.add_wire(wire)


# ==================== MAIN ====================
def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()