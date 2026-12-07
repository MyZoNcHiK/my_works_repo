import sys
from pathlib import Path
from PyQt5 import QtWidgets, QtGui, QtCore, uic

BASE = Path(__file__).resolve().parent

class Ui(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(BASE / 'disney.ui'), self)
        self.labels = [self.label, self.label_2, self.label_3,
                       self.label_4, self.label_5]
        self.pictures = [self.picture1, self.picture2, self.picture3,
                         self.picture4, self.picture5]
        self.buttons = [self.pushButton, self.pushButton_2, self.pushButton_3,
                        self.pushButton_4, self.pushButton_5]
        self.icons = {
            'Том': QtGui.QPixmap(str(BASE / 'assets' / 'tom.png')),
            'Джері': QtGui.QPixmap(str(BASE / 'assets' / 'jerry.png')),
            'Спайк': QtGui.QPixmap(str(BASE / 'assets' / 'spike.png')),
        }
        self.setWindowIcon(QtGui.QIcon(str(BASE / 'assets' / 'tom.png')))
        for i, button in enumerate(self.buttons):
            button.clicked.connect(lambda checked=False, index=i: self.jump(index))
        self.checkBox.toggled.connect(self.authorLabel.setVisible)
        self.spikeButton.toggled.connect(self.toggle_spike)
        self.resetButton.clicked.connect(self.reset)
        self.authorLabel.hide()
        self.reset()

    def jump(self, index):
        actor = self.labels[index].text()
        if not actor:
            self.statusLabel.setText('Ця позиція порожня. Оберіть персонажа.')
            return
        target = (index + 2) % len(self.labels)
        occupant = self.labels[target].text()
        if actor == 'Том' and occupant == 'Спайк':
            self.statusLabel.setText('Спайк перегородив Тому шлях!')
            return
        if occupant:
            self.statusLabel.setText(f'{actor} не може стрибнути: там уже {occupant}.')
            return
        self.labels[target].setText(actor)
        self.labels[index].setText('')
        self.moves += 1
        self.statusLabel.setText(f'{actor}: позиція {index + 1} → {target + 1}.')
        self.refresh()

    def toggle_spike(self, enabled):
        if enabled:
            # Спайк займає останню вільну позицію і теж може стрибати.
            for label in reversed(self.labels):
                if not label.text():
                    label.setText('Спайк')
                    break
            self.statusLabel.setText('Спайк на полі! Том не може стрибнути на його позицію.')
        else:
            for label in self.labels:
                if label.text() == 'Спайк':
                    label.clear()
            self.statusLabel.setText('Спайк залишив поле.')
        self.refresh()

    def reset(self):
        self.spikeButton.blockSignals(True)
        self.spikeButton.setChecked(False)
        self.spikeButton.blockSignals(False)
        for label, actor in zip(self.labels, ['Том', 'Джері', '', '', '']):
            label.setText(actor)
        self.moves = 0
        self.statusLabel.setText('Оберіть персонажа та натисніть «Стриб».')
        self.refresh()

    def refresh(self):
        for label, picture, button in zip(self.labels, self.pictures, self.buttons):
            actor = label.text()
            picture.clear()
            if actor:
                picture.setPixmap(self.icons[actor].scaled(
                    112, 112, QtCore.Qt.KeepAspectRatio,
                    QtCore.Qt.SmoothTransformation))
            else:
                picture.setText('—')
            button.setEnabled(bool(actor))
        self.movesLabel.setText(f'Стрибки: {self.moves}')
        self.spikeButton.setText('Прибрати Спайка' if self.spikeButton.isChecked()
                                 else 'Додати Спайка')

app = QtWidgets.QApplication(sys.argv)
window = Ui()
window.show()
sys.exit(app.exec_())
