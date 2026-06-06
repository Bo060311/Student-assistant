import os 
import sys
from PyQt6 import uic
from PyQt6.QtWidgets import (QPushButton, QLabel, QMainWindow, QMessageBox)

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class CalWindow(QMainWindow):
    def __init__(self, controller=None):
        super().__init__() 
        self.controller = controller 
        
        uic.loadUi(resource_path("current ui/calculator.ui"), self)
        self.text = ""
        
        self.btn_0.clicked.connect(lambda: self.add_char(self.btn_0.text()))
        self.btn_1.clicked.connect(lambda: self.add_char(self.btn_1.text()))
        self.btn_2.clicked.connect(lambda: self.add_char(self.btn_2.text()))
        self.btn_3.clicked.connect(lambda: self.add_char(self.btn_3.text()))
        self.btn_4.clicked.connect(lambda: self.add_char(self.btn_4.text()))
        self.btn_5.clicked.connect(lambda: self.add_char(self.btn_5.text()))
        self.btn_6.clicked.connect(lambda: self.add_char(self.btn_6.text()))
        self.btn_7.clicked.connect(lambda: self.add_char(self.btn_7.text()))
        self.btn_8.clicked.connect(lambda: self.add_char(self.btn_8.text()))
        self.btn_9.clicked.connect(lambda: self.add_char(self.btn_9.text()))
        self.btn_divide.clicked.connect(lambda: self.add_char("/"))
        self.btn_multiply.clicked.connect(lambda: self.add_char("*"))
        self.btn_minus.clicked.connect(lambda: self.add_char("-"))
        self.btn_plus.clicked.connect(lambda: self.add_char("+"))
        self.btn_AC.clicked.connect(self.clear_text)
        self.btn_equal.clicked.connect(self.calculate)
    
    # Ghi đè closeEvent để ẩn cửa sổ thay vì xóa vùng nhớ khi bấm nút X
    def closeEvent(self, event):
        event.ignore() 
        self.hide()     

    def add_char(self, char):
        if not len(self.text) > 10:
            self.text += char
            self.lblResult.setText(self.text)
            
    def clear_text(self):
        self.text = ""
        self.lblResult.setText(self.text)

    def show_message(self, text):
        msg = QMessageBox(self)
        msg.setText(text)
        return msg.exec()

    def calculate(self):
        if not self.text:
            return
        try:
            # Thực hiện tính toán chuỗi biểu thức bằng eval
            result = eval(self.text)
            self.text = str(result)
            self.lblResult.setText(self.text)
        except (ValueError, ZeroDivisionError, SyntaxError):
            self.show_message("Phép tính không hợp lệ hoặc chia cho 0!")
            self.text = ""
            self.lblResult.setText("")