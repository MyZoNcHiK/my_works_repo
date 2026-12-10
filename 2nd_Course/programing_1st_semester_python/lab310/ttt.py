from pathlib import Path
import random
from PyQt5 import QtWidgets, QtCore, QtGui, uic

BASE = Path(__file__).resolve().parent

class Ui(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(BASE / 'ttt.ui'), self)
        self.gra = ['rock', 'scissors', 'paper']
        self.names = ['Камінь', 'Ножиці', 'Папір']
        self.images = {name: QtGui.QPixmap(str(BASE / 'assets' / (name + '.png')))
                       for name in self.gra + ['win', 'draw', 'loss']}
        for i in range(3):
            button = self.findChild(QtWidgets.QPushButton, 'pushButton_' + str(i + 1))
            button.setIcon(QtGui.QIcon(self.images[self.gra[i]]))
            button.setIconSize(QtCore.QSize(72, 72))
            button.clicked.connect(self.check)
        self.authorButton.toggled.connect(self.show_author)
        self.resetButton.clicked.connect(self.reset)
        self.reset()

    def show_author(self, checked):
        self.authorLabel.setVisible(checked)
        self.authorButton.setText('Приховати автора' if checked else 'Про автора')

    def show_image(self, label, name):
        label.setPixmap(self.images[name].scaled(label.size(), QtCore.Qt.KeepAspectRatio,
                                                 QtCore.Qt.SmoothTransformation))

    def check(self):
        n = int(self.sender().objectName()[-1]) - 1
        k = random.randint(0, 2)
        self.show_image(self.playerImage, self.gra[n])
        self.show_image(self.label, self.gra[k])
        self.playerChoice.setText(self.names[n])
        self.computerChoice.setText(self.names[k])
        self.rounds += 1
        if n == k:
            result, image = 'Нічия', 'draw'
            self.draws += 1
            self.streak = 0
        elif (n == 0 and k == 1) or (n == 1 and k == 2) or (n == 2 and k == 0):
            result, image = 'Ви виграли', 'win'
            self.wins += 1
            self.streak += 1
            self.record = max(self.record, self.streak)
        else:
            result, image = "Виграв комп’ютер", 'loss'
            self.losses += 1
            self.streak = 0
        self.label_2.setText(result)
        self.show_image(self.resultImage, image)
        self.update_score()

    def update_score(self):
        self.roundLabel.setText(f'Зіграно партій: {self.rounds}')
        self.scoreLabel.setText(f'{self.wins} : {self.losses}')
        self.drawLabel.setText(f'Нічиї: {self.draws}')
        self.streakLabel.setText(f'Серія перемог: {self.streak}   |   Рекорд: {self.record}')

    def reset(self):
        self.rounds = self.wins = self.losses = self.draws = self.streak = self.record = 0
        for label in (self.playerImage, self.label, self.resultImage):
            label.clear()
            label.setText('—')
        self.playerChoice.setText('Ваш хід')
        self.computerChoice.setText('Очікування')
        self.label_2.setText('Оберіть фігуру')
        self.update_score()
        self.show_author(self.authorButton.isChecked())

if __name__ == '__main__':
    app = QtWidgets.QApplication([])
    window = Ui()
    window.show()
    app.exec_()
