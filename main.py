import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QComboBox, QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt


class StudentApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Управление студентами")
        self.setGeometry(100, 100, 700, 500)
        self.init_ui()
        self.init_db()

    def init_ui(self):
        # Поля ввода
        self.name_input = QLineEdit()
        self.age_input = QLineEdit()
        self.grade_input = QComboBox()
        self.grade_input.addItems(["A", "B", "C", "D", "F"])

        self.id_input = QLineEdit()
        self.age_filter_input = QLineEdit()

        # Кнопки
        add_btn = QPushButton("Добавить")
        show_btn = QPushButton("Показать всех")
        delete_btn = QPushButton("Удалить по ID")
        update_btn = QPushButton("Обновить по ID")
        filter_btn = QPushButton("Фильтр по возрасту")

        # Таблица
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Age", "Grade"])
        self.table.horizontalHeader().setStretchLastSection(True)

        # Слои
        layout = QVBoxLayout()

        form_layout = QHBoxLayout()
        form_layout.addWidget(QLabel("Name:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(QLabel("Age:"))
        form_layout.addWidget(self.age_input)
        form_layout.addWidget(QLabel("Grade:"))
        form_layout.addWidget(self.grade_input)
        layout.addLayout(form_layout)

        id_layout = QHBoxLayout()
        id_layout.addWidget(QLabel("ID:"))
        id_layout.addWidget(self.id_input)
        id_layout.addWidget(delete_btn)
        id_layout.addWidget(update_btn)
        layout.addLayout(id_layout)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Возраст >"))
        filter_layout.addWidget(self.age_filter_input)
        filter_layout.addWidget(filter_btn)
        layout.addLayout(filter_layout)

        button_layout = QHBoxLayout()
        button_layout.addWidget(add_btn)
        button_layout.addWidget(show_btn)
        layout.addLayout(button_layout)

        layout.addWidget(self.table)
        self.setLayout(layout)

        # Сигналы
        add_btn.clicked.connect(self.add_student)
        show_btn.clicked.connect(self.show_students)
        delete_btn.clicked.connect(self.delete_student)
        update_btn.clicked.connect(self.update_student)
        filter_btn.clicked.connect(self.filter_by_age)

    def init_db(self):
        """Создаёт таблицу при первом запуске"""
        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                grade TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def connect_db(self):
        """Подключение к базе данных"""
        return sqlite3.connect("students.db")

    def add_student(self):
        """Добавить студента"""
        name = self.name_input.text().strip()
        age_text = self.age_input.text().strip()
        grade = self.grade_input.currentText()

        if not name or not age_text:
            return

        try:
            age = int(age_text)
        except ValueError:
            return

        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (name, age, grade) VALUES (?, ?, ?)", (name, age, grade))
        conn.commit()
        conn.close()
        self.show_students()

        self.name_input.clear()
        self.age_input.clear()

    def show_students(self):
        """Показать всех студентов"""
        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        conn.close()
        self.display_data(rows)

    def delete_student(self):
        """Удалить студента по ID"""
        student_id = self.id_input.text().strip()
        if not student_id.isdigit():
            return
        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE id = ?", (int(student_id),))
        conn.commit()
        conn.close()
        self.show_students()

    def update_student(self):
        """Обновить студента по ID"""
        student_id = self.id_input.text().strip()
        name = self.name_input.text().strip()
        age_text = self.age_input.text().strip()
        grade = self.grade_input.currentText()

        if not student_id.isdigit() or not name or not age_text:
            return

        try:
            age = int(age_text)
        except ValueError:
            return

        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE students SET name = ?, age = ?, grade = ? WHERE id = ?",
            (name, age, grade, int(student_id))
        )
        conn.commit()
        conn.close()
        self.show_students()

    def filter_by_age(self):
        """Фильтрация студентов по возрасту"""
        age_text = self.age_filter_input.text().strip()
        if not age_text.isdigit():
            return
        age = int(age_text)

        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE age > ?", (age,))
        rows = cursor.fetchall()
        conn.close()
        self.display_data(rows)

    def display_data(self, rows):
        """Отображение данных в таблице"""
        self.table.setRowCount(0)
        for row_num, row_data in enumerate(rows):
            self.table.insertRow(row_num)
            for col_num, data in enumerate(row_data):
                item = QTableWidgetItem(str(data))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row_num, col_num, item)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StudentApp()
    window.show()
    sys.exit(app.exec())
