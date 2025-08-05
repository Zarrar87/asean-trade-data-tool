from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QComboBox, QFileDialog, QHBoxLayout, QSpinBox, QMessageBox)
from analytics import get_filtered_data, export_to_excel
from charts import plot_volume_by_year
from login_system import verify_user
from signup_system import create_user
import sys

class SignupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sign Up")
        layout = QVBoxLayout()

        self.user_input = QLineEdit()
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)

        layout.addWidget(QLabel("New Username"))
        layout.addWidget(self.user_input)
        layout.addWidget(QLabel("New Password"))
        layout.addWidget(self.pass_input)

        signup_btn = QPushButton("Sign Up")
        signup_btn.clicked.connect(self.handle_signup)
        layout.addWidget(signup_btn)
        self.setLayout(layout)

    def handle_signup(self):
        success = create_user(self.user_input.text(), self.pass_input.text())
        if success:
            QMessageBox.information(self, "Success", "Account created. You can now log in.")
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Username already exists.")

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")
        layout = QVBoxLayout()

        self.user_input = QLineEdit()
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)

        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.user_input)
        layout.addWidget(QLabel("Password"))
        layout.addWidget(self.pass_input)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        signup_btn = QPushButton("Sign Up")
        signup_btn.clicked.connect(self.open_signup)
        layout.addWidget(signup_btn)

        self.setLayout(layout)

    def handle_login(self):
        user = self.user_input.text()
        pwd = self.pass_input.text()
        role = verify_user(user, pwd)

        if role:
            self.main = MainWindow(role)
            self.main.show()
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Invalid credentials")

    def open_signup(self):
        self.signup = SignupWindow()
        self.signup.show()

class MainWindow(QWidget):
    def __init__(self, role):
        super().__init__()
        self.setWindowTitle("ASEAN AgroTrade Analytics")
        layout = QVBoxLayout()

        self.product_input = QLineEdit()
        self.country_input = QLineEdit()

        self.year_start = QSpinBox()
        self.year_start.setRange(2000, 2100)
        self.year_end = QSpinBox()
        self.year_end.setRange(2000, 2100)

        search_btn = QPushButton("Search")
        export_btn = QPushButton("Export to Excel")
        chart_btn = QPushButton("Plot Chart")

        layout.addWidget(QLabel("Product Name"))
        layout.addWidget(self.product_input)
        layout.addWidget(QLabel("Country (optional)"))
        layout.addWidget(self.country_input)

        year_layout = QHBoxLayout()
        year_layout.addWidget(QLabel("Start Year"))
        year_layout.addWidget(self.year_start)
        year_layout.addWidget(QLabel("End Year"))
        year_layout.addWidget(self.year_end)
        layout.addLayout(year_layout)

        layout.addWidget(search_btn)
        layout.addWidget(export_btn)
        layout.addWidget(chart_btn)

        self.setLayout(layout)

        search_btn.clicked.connect(self.search_data)
        export_btn.clicked.connect(self.export_data)
        chart_btn.clicked.connect(self.show_chart)

        self.result = None

    def search_data(self):
        product = self.product_input.text()
        country = self.country_input.text() or None
        start = self.year_start.value()
        end = self.year_end.value()

        self.result = get_filtered_data(product, country, start, end)
        QMessageBox.information(self, "Done", f"{len(self.result)} rows loaded")

    def export_data(self):
        if self.result is not None:
            path, _ = QFileDialog.getSaveFileName(self, "Save File", filter="Excel Files (*.xlsx)")
            if path:
                export_to_excel(self.result, path)
                QMessageBox.information(self, "Saved", "Data exported successfully!")

    def show_chart(self):
        if self.result is not None:
            plot_volume_by_year(self.result)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    login = LoginWindow()
    login.show()
    sys.exit(app.exec_())