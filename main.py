import json
import os
import sys

from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton

# Import các module từ thư mục con
from module.calculator import CalWindow
from module.converter import ConvertWindow
from module.menu import MenuWindow
from module.signin import SignInWindow
from module.signup import SignUpWindow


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
    # ĐẢM BẢO: Tạo thư mục data ngay khi app chạy nếu chưa tồn tại
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    return os.path.join(data_dir, "user_data.json")


class AppController:

    def __init__(self):
        self.app = QApplication(sys.argv)

        self.SignInPage = SignInWindow(self)
        self.SignUpPage = SignUpWindow(self)
        self.MenuPage = MenuWindow(self)
        self.CalPage = CalWindow(self)
        self.ConPage = ConvertWindow(self)

        # Kết nối sự kiện chuyển trang tại Controller chính
        self.SignInPage.goto_signup.clicked.connect(lambda: self.show_signup(self.SignInPage))
        self.SignUpPage.goto_signin.clicked.connect(lambda: self.show_signin(self.SignUpPage))
        self.MenuPage.btnLogout.clicked.connect(lambda: self.show_signin(self.MenuPage))

        self.MenuPage.btnCalculator.clicked.connect(self.calculator)
        self.MenuPage.btnUnitConverter.clicked.connect(self.converter)

        # Hiển thị trang đăng nhập đầu tiên
        self.SignInPage.show()

    def show_signup(self, page):
        page.close()
        self.SignUpPage.show()

    def show_signin(self, page):
        self.SignInPage.show()
        if page == self.MenuPage:
            self.list_widget_clear()  # Xóa danh sách task an toàn
        page.close()

    def list_widget_clear(self):
        # Kiểm tra nếu widget tồn tại thì mới xóa để tránh lỗi thuộc tính
        if hasattr(self.MenuPage, "listWidgetTasks"):
            self.MenuPage.listWidgetTasks.clear()

    def goto_menu(self):
        # Gọi hàm tìm tên dựa vào email đã đăng nhập
        if hasattr(self.MenuPage, "find_username"):
            self.MenuPage.find_username(self.SignInPage.current_user)

        self.SignInPage.close()
        self.MenuPage.show()

        if hasattr(self.MenuPage, "chatView"):
            self.MenuPage.chatView.clear()

        # Đọc dữ liệu từ file JSON ngoài đời thực
        json_path = get_json_path()
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []

        # Tìm các task của user hiện tại
        self.MenuPage.todo = []
        for user in data:
            if user.get("email") == self.SignInPage.current_user:
                self.MenuPage.todo = user.get("tasks", [])
                break

        if hasattr(self.MenuPage, "load_task"):
            self.MenuPage.load_task(self.MenuPage.todo)

        if hasattr(self.MenuPage, "stackedWidget"):
            self.MenuPage.stackedWidget.setCurrentIndex(0)

    def calculator(self):
        # Hiển thị cửa sổ máy tính độc lập hoặc thiết lập làm cửa sổ con tránh đè giao diện chính
        if not self.CalPage.parent():
            self.CalPage.setParent(self.MenuPage, self.CalPage.windowFlags())

        if hasattr(self.CalPage, "text"):
            self.CalPage.text = ""

        self.CalPage.show()
        self.CalPage.raise_()

    def converter(self):
        if not self.ConPage.parent():
            self.ConPage.setParent(self.MenuPage, self.ConPage.windowFlags())
        self.ConPage.show()
        self.ConPage.raise_()

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    controller = AppController()
    controller.run()