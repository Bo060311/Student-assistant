import json
import os
import sys
from PyQt6 import uic
from PyQt6.QtWidgets import QLabel, QMainWindow, QMessageBox, QPushButton


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def get_json_path():
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    data_dir = os.path.join(base_dir, "data")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    return os.path.join(data_dir, "user_data.json")


class SignInWindow(QMainWindow):

    def __init__(self, controller):
        super().__init__()
        uic.loadUi(resource_path("current ui/signinv3.ui"), self)
        self.controller = controller
        self.signin.clicked.connect(self.login)
        self.current_user = ""

    def show_message(self, text):
        msg = QMessageBox(self)
        msg.setWindowTitle("Thông báo")
        msg.setText(text)
        return msg.exec()

    def login(self):
        email = self.email.text().strip()
        password = self.password.text() 

        if email == "" or password == "":
            self.show_message("Không được để trống tài khoản hoặc mật khẩu!")
            return

        json_path = get_json_path()
        data = []

        try:#anticrash nha anh em
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []  

        user_found = False
        for user in data:
            if user.get("email") == email:
                if user.get("password") == password:
                    self.current_user = user["email"]
                    self.show_message("Đăng nhập thành công 🎉")

                    self.email.setText("")
                    self.password.setText("")

                    user_found = True
                    # Gọi controller chuyển trang sang Menu chính
                    self.controller.goto_menu()
                    break
                else:
                    user_found = "Found, but password is dumb"
                    break

        # Hiển thị thông báo dựa trên kết quả tìm kiếm tài khoản
        if not user_found:
            self.show_message("Tài khoản không tồn tại trên hệ thống!")
        elif user_found == "Found, but password is dumb":
            self.show_message("Sai mật khẩu, vui lòng kiểm tra lại!")