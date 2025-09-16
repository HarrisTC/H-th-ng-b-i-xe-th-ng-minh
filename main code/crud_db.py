import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QLineEdit, QMessageBox, QTableWidget, QTableWidgetItem
import mysql.connector
from PyQt5.QtCore import Qt
class DatabaseManager:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.connection = None
        self.cursor = None

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                user=self.username,
                password=self.password,
                host='localhost',
                database='card'
            )
            self.cursor = self.connection.cursor()
            return True
        except mysql.connector.Error as error:
            print("Error:", error)
            return False

    def disconnect(self):
        if self.connection:
            self.cursor.close()
            self.connection.close()

    def execute_query(self, query, data=None):
        try:
            self.cursor.execute(query, data)
            self.connection.commit()
            return True
        except mysql.connector.Error as error:
            print("Error:", error)
            self.connection.rollback()
            return False

    def fetch_data(self, query, data=None):
        self.cursor.execute(query, data)
        result = self.cursor.fetchall()
        return result

class LoginWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle('Login')
        self.setGeometry(300, 300, 300, 150)

        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        self.label_username = QLabel("Username:")
        self.username_input = QLineEdit()
        layout.addWidget(self.label_username)
        layout.addWidget(self.username_input)

        self.label_password = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.label_password)
        layout.addWidget(self.password_input)

        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self.login)
        layout.addWidget(self.login_btn)

        self.setLayout(layout)
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f0f0;
            }

            QLabel {
                font-size: 16px;
                margin-bottom: 10px;
                color: #333;
            }

            QLineEdit {
                padding: 8px;
                font-size: 16px;
                border: 2px solid #ddd;
                border-radius: 5px;
            }

            QPushButton {
                padding: 10px 20px;
                font-size: 16px;
                background-color: #4CAF50; /* Green */
                border: none;
                color: white;
                border-radius: 5px;
                cursor: pointer;
            }

            QPushButton:hover {
                background-color: #45a049;
            }
        """)

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()

        if username == "admin" and password == "20204748":
            if self.db.connect():
                self.open_CRUDApp()
                self.close()
            else:
                QMessageBox.warning(self, "Error", "Failed to connect to the database!")
        else:
            QMessageBox.warning(self, "Warning", "Incorrect username or password!")

    def open_CRUDApp(self):
        self.crud_app = CRUDApp(self.db)
        self.crud_app.show()


class CRUDApp(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.initUI()

    def initUI(self):
        self.setWindowTitle('CRUD Application')
        self.setGeometry(100, 100, 600, 400)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        self.label_uid = QLabel("UID:")
        self.uid_input = QLineEdit()
        layout.addWidget(self.label_uid)
        layout.addWidget(self.uid_input)

        self.label_day = QLabel("Day Created:")
        self.day_input = QLineEdit()
        layout.addWidget(self.label_day)
        layout.addWidget(self.day_input)

        self.label_in_use = QLabel("In Use:")
        self.in_use_input = QLineEdit()
        layout.addWidget(self.label_in_use)
        layout.addWidget(self.in_use_input)

        self.label_time = QLabel("Time In:")
        self.time_input = QLineEdit()
        layout.addWidget(self.label_time)
        layout.addWidget(self.time_input)

        self.insert_btn = QPushButton("Insert")
        self.insert_btn.clicked.connect(self.insert_data)
        layout.addWidget(self.insert_btn)

        self.table = QTableWidget()
        layout.addWidget(self.table)
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.clicked.connect(self.delete_data)
        layout.addWidget(self.delete_btn)

        self.setLayout(layout)

        self.load_data()
        self.setStyleSheet("""
        QWidget {
            font-family: Arial, sans-serif;
        }

        QLabel {
            font-size: 16px;
        }

        QLineEdit {
            padding: 5px;
            font-size: 16px;
        }

        QPushButton {
            padding: 5px 15px;
            font-size: 16px;
            background-color: #4CAF50; /* Green */
            border: none;
            color: white;
            border-radius: 4px;
            cursor: pointer;
            margin-top: 5px;
        }

        QPushButton:hover {
            background-color: #45a049;
        }

        QTableWidget {
            margin-top: 20px;
            border: 1px solid #ccc;
            border-collapse: collapse;
        }

        QTableWidget::item {
            padding: 5px;
        }

        QTableWidget::item:selected {
            background-color: #f0f0f0;
        }
    """)

    def load_data(self):
        query = "SELECT * FROM card_infor"
        result = self.db.fetch_data(query)

        if result:
            self.table.setRowCount(len(result))
            self.table.setColumnCount(len(result[0]))

            for i, row in enumerate(result):
                for j, col in enumerate(row):
                    self.table.setItem(i, j, QTableWidgetItem(str(col)))
        else:
            QMessageBox.warning(self, 'Warning', 'No data found.')

    def insert_data(self):
        uid = self.uid_input.text()
        day = self.day_input.text()
        in_use = self.in_use_input.text()
        time_in = self.time_input.text()

        if not (uid and day and in_use and time_in):
            QMessageBox.warning(self, 'Warning', 'Please fill all fields.')
            return

        query = "INSERT INTO card_infor (Uid, Day_create, In_use, Time_in) VALUES (%s, %s, %s, %s)"
        success = self.db.execute_query(query, (uid, day, in_use, time_in))
        if success:
            self.load_data()
            QMessageBox.information(self, 'Success', 'Data inserted successfully.')
        else:
            QMessageBox.warning(self, 'Error', 'Failed to insert data.')

    def delete_data(self):
        selected_row = self.table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, 'Warning', 'Please select a row to delete.')
            return

        uid = self.table.item(selected_row, 0).text()

        query = "DELETE FROM card_infor WHERE Uid = %s"
        success = self.db.execute_query(query, (uid,))
        if success:
            self.load_data()
            QMessageBox.information(self, 'Success', 'Data deleted successfully.')
        else:
            QMessageBox.warning(self, 'Error', 'Failed to delete data.')

if __name__ == '__main__':
    app = QApplication(sys.argv)
    db = DatabaseManager(username="root", password="08202002")
    login_window = LoginWindow(db=db)
    login_window.show()
    sys.exit(app.exec_())
