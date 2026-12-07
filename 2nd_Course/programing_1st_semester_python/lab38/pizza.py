import random
import sys
from pathlib import Path
from PyQt5 import QtCore, QtGui, QtWidgets, uic

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / 'assets'
ICONS_DIR = ASSETS_DIR / 'icons'
DEVELOPER = 'Назарук Максим'
DEVELOP_DATE = '07.12.2026'

TOPPING_INFO = {
    'Помідори': 12,
    'Подвійний сир': 15,
    'Курка': 18,
    'Ананас': 16,
    'Кукурудза': 10,
    'Гриби': 14,
    'Оливки': 11,
}

DRINK_INFO = {
    'Без напою': (0, 'no_drink.png'),
    'Сік': (18, 'juice.png'),
    'Чай': (15, 'tea.png'),
    'Гарячий шоколад': (28, 'hot_chocolate.png'),
}

TOPPING_ICONS = {
    'Помідори': 'tomatoes', 'Подвійний сир': 'cheese', 'Курка': 'chicken',
    'Ананас': 'pineapple', 'Кукурудза': 'corn', 'Гриби': 'mushrooms',
    'Оливки': 'olives',
}
TOPPING_PIECES = {
    'Помідори': 'tomatoes', 'Подвійний сир': 'cheese_piece', 'Курка': 'chicken_piece',
    'Ананас': 'pineapple_piece', 'Кукурудза': 'corn_piece', 'Гриби': 'mushrooms',
    'Оливки': 'olives',
}



class PizzaWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(BASE_DIR / 'pizza.ui'), self)

        # Reserve the drink area before giving the remaining height to the pizza.
        self.labelPreview.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Ignored)
        self.labelDrinkImage.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        self.labelDrinkImage.setFixedHeight(136)
        self.label_4.setFixedHeight(23)
        self.label_5.setFixedHeight(23)
        self.verticalLayout_2.setStretch(0, 0)
        self.verticalLayout_2.setStretch(1, 1)
        self.verticalLayout_2.setStretch(2, 0)
        self.verticalLayout_2.setStretch(3, 0)
        self.base_price = 20
        self.base_pixmap = QtGui.QPixmap(str(ASSETS_DIR / 'pizza_base.png'))
        self.drink_pixmaps = {
            name: (QtGui.QPixmap(str(ASSETS_DIR / filename)) if filename else QtGui.QPixmap())
            for name, (_, filename) in DRINK_INFO.items()
        }

        self.topping_boxes = {
            'Помідори': self.checkTomatoes,
            'Подвійний сир': self.checkCheese,
            'Курка': self.checkChicken,
            'Ананас': self.checkPineapple,
            'Кукурудза': self.checkCorn,
            'Гриби': self.checkMushrooms,
            'Оливки': self.checkOlives,
        }
        self.size_buttons = {
            'Мала': self.radioSmall,
            'Середня': self.radioMedium,
            'Велика': self.radioLarge,
        }
        self.size_multipliers = {
            'Мала': 0.75,
            'Середня': 1.00,
            'Велика': 1.25,
        }

        self.setWindowIcon(self.icon('pizza_base'))
        self.piece_pixmaps = {name: QtGui.QPixmap(str(ICONS_DIR / (piece + '.png')))
                              for name, piece in TOPPING_PIECES.items()}
        for name, box in self.topping_boxes.items():
            box.setIcon(self.icon(TOPPING_ICONS[name]))
            box.setIconSize(QtCore.QSize(30, 30))
        for name, key in zip(self.size_buttons, ('small', 'medium', 'large')):
            self.size_buttons[name].setIcon(self.icon(key))
            self.size_buttons[name].setIconSize(QtCore.QSize(30, 30))
        for button, key in ((self.buttonOrder, 'order'), (self.buttonChef, 'chef'),
                            (self.buttonClear, 'clear')):
            button.setIcon(self.icon(key))
            button.setIconSize(QtCore.QSize(23, 23))
        self.comboDrink.clear()
        self.comboDrink.setIconSize(QtCore.QSize(29, 29))
        for drink, (price, filename) in DRINK_INFO.items():
            title = f'{drink}  ·  {price} грн' if price else drink
            self.comboDrink.addItem(QtGui.QIcon(str(ASSETS_DIR / filename)), title, drink)

        self.buttonOrder.clicked.connect(self.make_order)
        self.buttonClear.clicked.connect(lambda: self.clear_form())
        self.buttonChef.clicked.connect(self.chef_choice)

        for cb in self.topping_boxes.values():
            cb.toggled.connect(self.update_ui)
        for rb in self.size_buttons.values():
            rb.toggled.connect(self.update_ui)
        self.comboDrink.currentIndexChanged.connect(self.update_ui)

        self.labelFooter.setText(f'Розробник: {DEVELOPER}    |    Дата розробки: {DEVELOP_DATE}')
        self.clear_form(initial=True)

        # Render after Qt has assigned the final sizes, including on resize.
        self.preview_timer = QtCore.QTimer(self)
        self.preview_timer.setSingleShot(True)
        self.preview_timer.timeout.connect(self.refresh_preview_sizes)
        for widget in (self.previewFrame, self.labelPreview, self.labelDrinkImage):
            widget.installEventFilter(self)
        self.preview_timer.start(0)

    def eventFilter(self, obj, event):
        if event.type() in (QtCore.QEvent.Resize, QtCore.QEvent.Show):
            if obj in (self.previewFrame, self.labelPreview, self.labelDrinkImage):
                self.preview_timer.start(0)
        return super().eventFilter(obj, event)

    def refresh_preview_sizes(self):
        layout = self.verticalLayout_2
        margins = layout.contentsMargins()
        # Explicitly cap the pizza panel so it cannot cover the drink or its title.
        reserved = (margins.top() + margins.bottom() + 3 * layout.spacing()
                    + self.label_4.height() + self.label_5.height()
                    + self.labelDrinkImage.height() + 4)
        available = self.previewFrame.contentsRect().height() - reserved
        maximum = max(self.labelPreview.minimumHeight(), available)
        if self.labelPreview.maximumHeight() != maximum:
            self.labelPreview.setMaximumHeight(maximum)
        layout.activate()
        self.update_preview()
        self.update_drink_preview()

    def icon(self, name):
        return QtGui.QIcon(str(ICONS_DIR / (name + '.png')))

    def selected_size(self):
        for name, button in self.size_buttons.items():
            if button.isChecked():
                return name
        return 'Середня'

    def selected_toppings(self):
        return [name for name, box in self.topping_boxes.items() if box.isChecked()]

    def selected_drink(self):
        return self.comboDrink.currentData() or 'Без напою'

    def calculate_prices(self):
        toppings = self.selected_toppings()
        drink_name = self.selected_drink()
        pizza_price = self.base_price + sum(TOPPING_INFO[name] for name in toppings)
        pizza_price *= self.size_multipliers[self.selected_size()]
        drink_price = DRINK_INFO[drink_name][0]
        total = pizza_price + drink_price
        return round(pizza_price, 2), drink_price, round(total, 2)

    def update_ui(self):
        self.update_preview()
        self.update_drink_preview()
        self.update_summary()

    def clear_form(self, initial=False):
        self.radioMedium.setChecked(True)
        for cb in self.topping_boxes.values():
            cb.setChecked(False)
        self.comboDrink.setCurrentIndex(self.comboDrink.findData('Без напою'))
        if initial:
            self.labelStatus.setText('Оберіть розмір, начинки та напій. Натисніть «Піца від шефа» для випадкового набору.')
        else:
            self.labelStatus.setText('Форму очищено. Можна створити нове замовлення.')
        self.update_ui()

    def chef_choice(self):
        size_name = random.choice(list(self.size_buttons.keys()))
        self.size_buttons[size_name].setChecked(True)

        for cb in self.topping_boxes.values():
            cb.setChecked(False)

        count = random.randint(2, 5)
        for name in random.sample(list(self.topping_boxes.keys()), count):
            self.topping_boxes[name].setChecked(True)

        self.comboDrink.setCurrentIndex(self.comboDrink.findData(random.choice(list(DRINK_INFO))))
        self.labelStatus.setText('Фішка проєкту: «Піца від шефа» обрала випадковий авторський набір.')
        self.update_ui()

    def make_order(self):
        size_name = self.selected_size()
        toppings = self.selected_toppings()
        drink_name = self.selected_drink()
        pizza_price, drink_price, total = self.calculate_prices()
        order_text = [
            'Ваше замовлення оформлено!',
            f'Розмір піци: {size_name}',
            'Начинки: ' + (', '.join(toppings) if toppings else 'без додаткових начинок'),
            f'Напій: {drink_name}',
            f'Вартість піци: {pizza_price:.2f} грн',
            f'Вартість напою: {drink_price:.2f} грн',
            f'До сплати: {total:.2f} грн',
        ]
        bake_time = 10 + len(toppings) * 2
        order_text.append(f'Орієнтовний час приготування: {bake_time} хв')
        QtWidgets.QMessageBox.information(self, 'Піцерія', '\n'.join(order_text))
        self.labelStatus.setText(f'Замовлення оформлено. Сума: {total:.2f} грн.')

    def update_summary(self):
        size_name = self.selected_size()
        toppings = self.selected_toppings()
        drink_name = self.selected_drink()
        pizza_price, drink_price, total = self.calculate_prices()

        topping_text = ', '.join(
            f'{name} (+{TOPPING_INFO[name]} грн)' for name in toppings
        ) if toppings else 'не обрано'
        summary = [
            f'Основа: {self.base_price} грн  |  Розмір: {size_name} × {self.size_multipliers[size_name]:.2f}',
            f'Начинки: {topping_text}',
            f'Напій: {drink_name} (+{drink_price} грн)',
            f'Вартість піци: {pizza_price:.2f} грн',
        ]
        self.labelSummary.setText('\n'.join(summary))
        self.labelTotal.setText(f'{total:.2f} грн')

    def update_drink_preview(self):
        drink_name = self.selected_drink()
        pixmap = self.drink_pixmaps.get(drink_name, QtGui.QPixmap())
        if pixmap.isNull():
            self.labelDrinkImage.setText(drink_name)
        else:
            side = max(1, min(120, self.labelDrinkImage.width() - 12, self.labelDrinkImage.height() - 12))
            self.labelDrinkImage.setPixmap(pixmap.scaled(side, side,
                QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        self.labelDrinkImage.setToolTip(drink_name)

    def update_preview(self):
        # A flat icon composition; size and each topping are reflected immediately.
        import math
        side = max(1, min(self.labelPreview.width(), self.labelPreview.height()) - 16)
        canvas = QtGui.QPixmap(side, side)
        canvas.fill(QtCore.Qt.transparent)
        painter = QtGui.QPainter(canvas)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
        scale = {'Мала': 0.73, 'Середня': 0.87, 'Велика': 1.0}[self.selected_size()]
        diameter = int(side * scale)
        center = side / 2
        rect = QtCore.QRect(int(center - diameter / 2), int(center - diameter / 2), diameter, diameter)
        painter.drawPixmap(rect, self.base_pixmap)

        # Stable positions in seven groups; no random jumps when a box is toggled.
        # Golden-angle distribution keeps the pieces within the cheese area.
        all_names = list(TOPPING_INFO)
        for name in self.selected_toppings():
            index = all_names.index(name)
            pixmap = self.piece_pixmaps[name]
            for k in range(5):
                n = index + k * len(all_names)
                angle = n * 2.3999632297
                distance = diameter * 0.30 * math.sqrt((n + 0.5) / 35)
                x = center + math.cos(angle) * distance
                y = center + math.sin(angle) * distance
                piece = diameter * (0.080 if name == 'Кукурудза' else 0.119)
                painter.save()
                painter.translate(x, y)
                painter.rotate((n * 37) % 360)
                painter.drawPixmap(QtCore.QRect(int(-piece / 2), int(-piece / 2), int(piece), int(piece)), pixmap)
                painter.restore()
        painter.end()
        self.labelPreview.setPixmap(canvas)


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = PizzaWindow()
    window.show()
    sys.exit(app.exec_())
