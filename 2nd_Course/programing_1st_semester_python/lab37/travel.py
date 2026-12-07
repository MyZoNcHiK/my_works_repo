import sys
from pathlib import Path
from PyQt5 import QtWidgets, uic, QtCore, QtGui

BASE = Path(__file__).resolve().parent
CITIES = [
    ('Луцьк', 'lutsk', 'Замок Любарта — символ Луцька. Старе місто зберігає середньовічні вежі, храми та затишні вулиці.', 'Увечері варто звернути увагу на силуети старовинних веж і атмосферу історичного центру.'),
    ('Володимир', 'volodymyr', 'Одне з давніх міст Волині. Успенський собор XII століття нагадує про княжу добу.', 'Увечері стародавні храми й тихі вулиці створюють особливу атмосферу.'),
    ('Ковель', 'kovel', 'Важливий залізничний вузол Волині. Тут можна побачити вокзал, міські парки та костел Святої Анни.', 'Вечірній вокзал і міські вулиці відкривають інший бік Ковеля.'),
    ('Нововолинськ', 'novovolynsk', 'Історичне місто Волині.', 'Вечірня прогулянка вулицями Нововолинська.'),
    ('Горохів', 'horokhiv', 'Історичне місто на півдні Волині.', 'Вечірня прогулянка центром Горохова.')
]

class Ui(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(BASE / 'travel.ui'), self)
        self.current = 0
        self.settings = QtCore.QSettings('TravelVolyn', 'Passport')
        self.visited = set(self.settings.value('visited', [], type=list)) & {c[1] for c in CITIES}
        self.buttons = []
        self.group = QtWidgets.QButtonGroup(self)
        for i in range(len(CITIES)):
            button = self.findChild(QtWidgets.QPushButton, 'city' + str(i))
            self.group.addButton(button, i)
            button.clicked.connect(lambda checked=False, index=i: self.buttonPressed(index))
            self.buttons.append(button)
        self.checkBox = self.findChild(QtWidgets.QCheckBox, 'checkBox')
        self.label = self.findChild(QtWidgets.QLabel, 'label')
        self.label_2 = self.findChild(QtWidgets.QLabel, 'label_2')
        self.checkBox.toggled.connect(self.refresh)
        self.aboutButton.clicked.connect(self.about)
        self.visitButton.clicked.connect(self.visit)
        self.resetButton.clicked.connect(self.reset)
        self.photoButton.clicked.connect(self.add_photo)
        self.buttonPressed(0)

    def buttonPressed(self, index):
        self.current = index
        self.buttons[index].setChecked(True)
        self.refresh()
        self.update_passport()

    def photo_path(self):
        key = CITIES[self.current][1]
        mode = 'night' if self.checkBox.isChecked() else 'day'
        return BASE / 'photos' / (key + '_' + mode + '.jpg')

    def refresh(self, checked=False):
        name, key, day, night = CITIES[self.current]
        self.cityTitle.setText(name)
        self.label_2.setText(night if self.checkBox.isChecked() else day)
        self.photoStatus.setText('Нічне фото' if self.checkBox.isChecked() else 'Денне фото')
        path = self.photo_path()
        pixmap = QtGui.QPixmap(str(path))
        if pixmap.isNull():
            self.label.clear()
            self.label.setText('Фото ще не додано\n' + path.name + '\nНатисніть «Додати фото з файлу»')
        else:
            self.label.setPixmap(pixmap.scaled(self.label.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'current'):
            self.refresh()

    def add_photo(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'Виберіть фото', '', 'Зображення (*.jpg *.jpeg *.png *.webp)')
        if not path:
            return
        image = QtGui.QImage(path)
        target = self.photo_path()
        target.parent.mkdir(exist_ok=True)
        if image.isNull() or not image.save(str(target), 'JPEG', 90):
            QtWidgets.QMessageBox.warning(self, 'Помилка', 'Не вдалося зберегти фото.')
            return
        self.refresh()

    def update_passport(self):
        self.progress.setValue(len(self.visited))
        self.progressText.setText(f'Відвідано {len(self.visited)} із 5 міст')
        for button, (name, key, *_) in zip(self.buttons, CITIES):
            button.setText(('✓  ' if key in self.visited else '') + name)
        key = CITIES[self.current][1]
        self.visitButton.setText('Скасувати відвідування' if key in self.visited else 'Позначити відвіданим')
        self.settings.setValue('visited', sorted(self.visited))

    def visit(self):
        key = CITIES[self.current][1]
        if key in self.visited:
            self.visited.remove(key)
        else:
            self.visited.add(key)
        self.update_passport()
        if len(self.visited) == 5:
            QtWidgets.QMessageBox.information(self, 'Маршрут завершено', 'Вітаємо! Ви відвідали всі п’ять міст Волині.')

    def reset(self):
        if QtWidgets.QMessageBox.question(self, 'Скидання', 'Очистити паспорт мандрівника?') == QtWidgets.QMessageBox.Yes:
            self.visited.clear()
            self.update_passport()

    def about(self):
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle('Про програму')
        dialog.setFixedSize(390, 300)
        dialog.setStyleSheet(self.styleSheet())
        layout = QtWidgets.QVBoxLayout(dialog)
        logo = QtWidgets.QLabel()
        logo.setAlignment(QtCore.Qt.AlignCenter)
        pix = QtGui.QPixmap(100, 100)
        pix.fill(QtCore.Qt.transparent)
        painter = QtGui.QPainter(pix)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setPen(QtGui.QPen(QtGui.QColor('#FF5555'), 4))
        painter.drawEllipse(8, 8, 84, 84)
        painter.setBrush(QtGui.QColor('#FF5555'))
        painter.drawPolygon(QtGui.QPolygon([QtCore.QPoint(69, 28), QtCore.QPoint(56, 56), QtCore.QPoint(30, 72), QtCore.QPoint(44, 43)]))
        painter.end()
        logo.setPixmap(pix)
        layout.addWidget(logo)
        for text in ['Подорожі Волинню', 'Розробник: Назарук Максим', 'Дата розробки: 03.12.2026']:
            label = QtWidgets.QLabel(text)
            label.setAlignment(QtCore.Qt.AlignCenter)
            layout.addWidget(label)
        close = QtWidgets.QPushButton('Закрити')
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec_()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = Ui()
    window.show()
    sys.exit(app.exec_())


