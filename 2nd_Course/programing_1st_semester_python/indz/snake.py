import random
import math
import colorsys
from pathlib import Path
from PyQt5 import QtCore, QtGui, QtWidgets, uic

COLS, ROWS = 24, 18
CELL = 34
SPEEDS = (180, 120, 70)
COLORS = [('Білий', '#e7e7e7'), ('Зелений', '#80d69e'),
          ('Блакитний', '#73b9ef'), ('Фіолетовий', '#b69af0'),
          ('Жовтий', '#f1d174'), ('Червоний', '#ef7777'),
          ('Рожевий', '#ed9dc7'), ('Бірюзовий', '#61d4cc')]
GATE_ANIMATION = 900  # ms


def portal_colors(color):
    """The snake's exact color and two analogous hues (±30°)."""
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, saturation, value = colorsys.rgb_to_hsv(r, g, b)
    # White/gray has no defined hue; use a cool blue reference instead.
    if saturation < 0.05:
        hue = 225 / 360
        saturation = 0.48
    saturation = max(0.35, saturation)
    value = max(0.72, value)

    def neighbor(offset):
        rgb = colorsys.hsv_to_rgb((hue + offset / 360) % 1, saturation, value)
        return '#' + ''.join(f'{round(channel * 255):02x}' for channel in rgb)

    return color, neighbor(-30), neighbor(30)


class Game:
    def __init__(self):
        self.portals_enabled = False
        self.features = dict(arrows=False, gold=False, ice=False)
        self.portal_palette = portal_colors(COLORS[0][1])
        self.reset()

    def reset(self):
        x, y = COLS // 2, ROWS // 2
        self.snake = [(x, y), (x - 1, y), (x - 2, y)]
        self.previous = self.snake.copy()
        self.direction = self.next_direction = (1, 0)
        self.turned = False
        self.score = 0
        self.state = 'ready'
        self.reason = ''
        self.time = 0
        self.portals = [dict(color=color, ends=None, old=None, phase='closed',
                             since=0, deadline=0 if i == 0 else random.randint(1500, 4000))
                        for i, color in enumerate(self.portal_palette)]
        self.events = {}
        self.due = {key: random.randint(4500, 10000) for key in self.features}
        self.ice_lock = False
        self.spawn_food()
        if self.portals_enabled:
            self.update_gates()

    def set_color(self, color):
        self.portal_palette = portal_colors(color)
        for gate, shade in zip(self.portals, self.portal_palette):
            gate['color'] = shade

    def spawn_food(self):
        reserved = {cell for gate in self.portals for cell in (gate['ends'] or ())}
        reserved.update(self.event_cells())
        free = [(x, y) for y in range(ROWS) for x in range(COLS)
                if (x, y) not in self.snake and (x, y) not in reserved]
        # Portal cells remain traversable if the rest of the board is full.
        if not free:
            free = [(x, y) for y in range(ROWS) for x in range(COLS)
                    if (x, y) not in self.snake]
        self.food = random.choice(free) if free else None

    def turn(self, direction):
        dx, dy = self.direction
        if self.ice_lock:
            return
        if not self.turned and direction not in (self.direction, (-dx, -dy)):
            self.next_direction = direction
            self.turned = True

    def lose(self, reason):
        self.state = 'lost'
        self.reason = reason

    def new_ends(self, gate):
        blocked = set(self.snake) | set(self.previous) | set(gate['old'] or ())
        blocked.add(self.food)
        blocked.update(self.event_cells())
        for other in self.portals:
            if other is not gate:
                blocked.update(other['ends'] or ())
        # Opposite walls keep the movement direction after teleportation.
        # Corners are excluded so that the exit direction is unambiguous.
        walls = [([(0, y) for y in range(1, ROWS - 1)],
                  [(COLS - 1, y) for y in range(1, ROWS - 1)]),
                 ([(x, 0) for x in range(1, COLS - 1)],
                  [(x, ROWS - 1) for x in range(1, COLS - 1)])]
        random.shuffle(walls)
        for first, second in walls:
            a = [cell for cell in first if cell not in blocked]
            b = [cell for cell in second if cell not in blocked]
            if a and b:
                return random.choice(a), random.choice(b)
        return None

    def phase(self, gate, phase, duration):
        gate.update(phase=phase, since=self.time, deadline=self.time + duration)

    def close_gate(self, gate):
        gate['old'] = gate['ends']
        gate['ends'] = None
        self.phase(gate, 'closed', random.randint(1800, 4500))

    def set_portals(self, enabled):
        self.portals_enabled = enabled
        if enabled:
            for i, gate in enumerate(self.portals):
                if gate['phase'] == 'closed':
                    gate['deadline'] = self.time + (0 if i == 0 else random.randint(800, 3000))
        elif self.state != 'running':
            occupied = set(self.snake) | set(self.previous)
            for gate in self.portals:
                if gate['ends'] and not occupied.intersection(gate['ends']):
                    self.close_gate(gate)
        self.update_gates()

    def update_gates(self):
        # Keep both ends available while any logical or animated segment
        # occupies either end. A closing gate can still be used until it vanishes.
        occupied = set(self.snake) | set(self.previous)
        for gate in self.portals:
            phase = gate['phase']
            due = self.time >= gate['deadline']
            busy = bool(occupied.intersection(gate['ends'] or ()))
            if phase == 'closed':
                if self.portals_enabled and due:
                    gate['ends'] = self.new_ends(gate)
                    if gate['ends'] is None:
                        gate['deadline'] = self.time + 500
                    else:
                        self.phase(gate, 'opening', GATE_ANIMATION)
            elif phase == 'opening':
                if not self.portals_enabled and not busy:
                    self.close_gate(gate)
                elif due:
                    self.phase(gate, 'open', random.randint(5000, 9500))
            elif phase == 'open':
                if (due or not self.portals_enabled) and not busy:
                    self.phase(gate, 'closing', GATE_ANIMATION)
            elif phase == 'closing':
                if busy:
                    # Cancel closing and restore full size immediately if entered.
                    self.phase(gate, 'open', 500)
                elif due:
                    self.close_gate(gate)

    def event_cells(self):
        return {cell for event in self.events.values() for cell in event['cells']}

    def set_feature(self, key, enabled):
        self.features[key] = enabled
        self.events.pop(key, None)
        self.due[key] = self.time + random.randint(1500, 3500)
        if key == 'ice':
            self.ice_lock = False

    def spawn_event(self, key):
        blocked = set(self.snake) | set(self.previous) | self.event_cells()
        blocked.add(self.food)
        for gate in self.portals:
            blocked.update(gate['ends'] or ())
        x, y = self.snake[0]
        free = [(a, b) for b in range(2, ROWS - 2) for a in range(2, COLS - 2)
                if (a, b) not in blocked and abs(a-x)+abs(b-y) >= 4]
        random.shuffle(free)
        for a, b in free:
            cells = {(a,b)}
            if key == 'ice':
                cells = {(a,b),(a+1,b),(a,b+1),(a+1,b+1)}
                if cells & blocked:
                    continue
            event = dict(cells=cells, until=self.time + (8000 if key == 'gold' else 14000))
            if key == 'arrows':
                event['direction'] = random.choice(((1,0),(-1,0),(0,1),(0,-1)))
            self.events[key] = event
            return

    def update_events(self, elapsed):
        self.time += elapsed
        self.update_gates()
        for key, enabled in self.features.items():
            if key in self.events and self.time >= self.events[key]['until']:
                del self.events[key]
                self.due[key] = self.time + random.randint(6000, 14000)
            if enabled and key not in self.events and self.time >= self.due[key]:
                self.spawn_event(key)
                self.due[key] = self.time + random.randint(6000, 14000)
        if 'ice' not in self.events:
            self.ice_lock = False

    def safe_route(self, origin, direction, ice=()):
        # Simulate the forced straight movement and check that at least
        # one non-reversing exit is available. Conservative: current body
        # cells count as blocked even if the tail would move away.
        blocked = set(self.snake)
        dx, dy = direction
        x, y = origin
        while True:
            x, y = x+dx, y+dy
            if not (0 <= x < COLS and 0 <= y < ROWS) or (x,y) in blocked:
                return False
            if (x,y) not in ice:
                break
        return any(0 <= x+a < COLS and 0 <= y+b < ROWS and (x+a,y+b) not in blocked
                   for a,b in (direction,(-dy,dx),(dy,-dx)))

    def step(self):
        self.direction = self.next_direction
        self.turned = False
        x, y = self.snake[0]
        dx, dy = self.direction
        head = (x + dx, y + dy)
        if not (0 <= head[0] < COLS and 0 <= head[1] < ROWS):
            for gate in self.portals:
                ends = gate['ends']
                if gate['phase'] in ('open', 'closing') and ends and (x, y) in ends:
                    head = ends[1] if (x, y) == ends[0] else ends[0]
                    break
            else:
                self.lose('Зіткнення зі стіною')
                return
        gold = head in self.events.get('gold', {}).get('cells', ())
        grows = head == self.food or gold
        body = self.snake if grows else self.snake[:-1]
        if head in body:
            self.lose('Зіткнення з власним тілом')
            return
        self.previous = self.snake.copy()
        self.snake.insert(0, head)
        if grows:
            self.score += 5 if gold else 1
            if gold:
                self.events.pop('gold')
                self.due['gold'] = self.time + random.randint(9000, 18000)
            else:
                self.spawn_food()
            if len(set(self.snake)) == COLS * ROWS:
                self.state = 'won'
        else:
            self.snake.pop()
        ice = self.events.get('ice', {}).get('cells', ())
        arrow = self.events.get('arrows', {})
        if head in arrow.get('cells', ()):
            forced = arrow['direction']
            if forced != (-dx,-dy) and self.safe_route(head, forced, ice):
                self.direction = self.next_direction = forced
                self.turned = True
            else:
                # Unsafe arrows disappear rather than forcing a fatal move.
                self.events.pop('arrows')
                self.due['arrows'] = self.time + 4000
        self.ice_lock = head in ice and self.safe_route(head, self.next_direction, ice)
        self.update_gates()


class Board(QtWidgets.QWidget):
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.fraction = 1.0
        self.color = QtGui.QColor(COLORS[0][1])
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.setMinimumSize(360, 270)

    def paintEvent(self, event):
        g = self.game
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.fillRect(self.rect(), QtGui.QColor('#141414'))
        w, h = COLS * CELL, ROWS * CELL
        scale = min((self.width() - 12) / w, (self.height() - 12) / h)
        p.translate((self.width() - w * scale) / 2, (self.height() - h * scale) / 2)
        p.scale(scale, scale)
        p.setPen(QtCore.Qt.NoPen)
        for y in range(ROWS):
            for x in range(COLS):
                p.fillRect(x * CELL, y * CELL, CELL, CELL,
                           QtGui.QColor('#222222' if (x + y) % 2 else '#272727'))
        # Closed portals are invisible; appearing and disappearing gates
        # expand/contract along the wall with a short colored pulse.
        p.setBrush(QtCore.Qt.NoBrush)
        p.setPen(QtGui.QPen(QtGui.QColor('#656565'), 2))
        p.drawRect(QtCore.QRectF(0, 0, w, h))
        for gate in g.portals:
            phase = gate['phase']
            if phase == 'closed' or not gate['ends']:
                continue
            t = max(0.0, min(1.0, (g.time - gate['since']) / GATE_ANIMATION))
            amount = t if phase == 'opening' else 1 - t if phase == 'closing' else 1.0
            if amount <= 0:
                continue
            amount = amount * amount * (3 - 2 * amount)
            pulse = 0.75 + 0.25 * math.cos(g.time / 75) if phase != 'open' else 1.0
            for x, y in gate['ends']:
                c = QtGui.QColor(gate['color'])
                shade = QtGui.QColor(c)
                shade.setAlpha(int(65 * amount * pulse))
                p.fillRect(x * CELL, y * CELL, CELL, CELL, shade)
                c.setAlpha(int(255 * pulse * min(1, amount * 2)))
                p.setPen(QtGui.QPen(c, 5, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap))
                a, b = x * CELL, y * CELL
                half = (CELL / 2 - 4) * amount
                if x in (0, COLS - 1):
                    edge = a if x == 0 else a + CELL
                    p.drawLine(QtCore.QPointF(edge, b + CELL / 2 - half),
                               QtCore.QPointF(edge, b + CELL / 2 + half))
                else:
                    edge = b if y == 0 else b + CELL
                    p.drawLine(QtCore.QPointF(a + CELL / 2 - half, edge),
                               QtCore.QPointF(a + CELL / 2 + half, edge))
        p.setPen(QtCore.Qt.NoPen)
        for key, event in g.events.items():
            for x, y in event['cells']:
                cx, cy = (x+.5)*CELL, (y+.5)*CELL
                color = {'ice':'#76b9df','arrows':'#79cbb2','gold':'#f1cf65'}[key]
                c = QtGui.QColor(color)
                shade = QtGui.QColor(c); shade.setAlpha(65)
                p.setPen(QtCore.Qt.NoPen); p.setBrush(shade)
                p.drawRoundedRect(QtCore.QRectF(x*CELL+2,y*CELL+2,CELL-4,CELL-4),4,4)
                p.setPen(QtGui.QPen(c,2.5,QtCore.Qt.SolidLine,QtCore.Qt.RoundCap))
                p.setBrush(QtCore.Qt.NoBrush)
                if key == 'arrows':
                    dx,dy = event['direction']
                    p.drawLine(QtCore.QPointF(cx-dx*10,cy-dy*10),QtCore.QPointF(cx+dx*10,cy+dy*10))
                    for sign in (-1,1):
                        p.drawLine(QtCore.QPointF(cx+dx*10,cy+dy*10),QtCore.QPointF(cx+dx*2-dy*sign*6,cy+dy*2+dx*sign*6))
                elif key == 'gold':
                    p.setBrush(c); p.drawEllipse(QtCore.QPointF(cx,cy),8,8)
                else:
                    for angle in (0,math.pi/3,2*math.pi/3):
                        a,b = math.cos(angle)*9, math.sin(angle)*9
                        p.drawLine(QtCore.QPointF(cx-a,cy-b),QtCore.QPointF(cx+a,cy+b))
        p.setPen(QtCore.Qt.NoPen)
        if g.food is not None:
            x, y = g.food
            p.setBrush(QtGui.QColor('#ffffff'))
            p.drawEllipse(x * CELL + 9, y * CELL + 9, CELL - 18, CELL - 18)
        points = []
        t = self.fraction
        for i, (x, y) in enumerate(g.snake):
            ox, oy = g.previous[min(i, len(g.previous) - 1)]
            # Teleported segments jump between gates, never across the board.
            if abs(x - ox) + abs(y - oy) <= 1:
                x, y = ox + (x - ox) * t, oy + (y - oy) * t
            points.append(QtCore.QPointF((x + .5) * CELL, (y + .5) * CELL))
        body_color = self.color.darker(125)
        head_color = QtGui.QColor(self.color)
        # Individual square segments, interpolated as before, without a connecting line.
        p.setPen(QtGui.QPen(QtGui.QColor('#202020'), 1.5))
        for i in range(len(points) - 1, -1, -1):
            a = points[i]
            p.setBrush(head_color if i == 0 else body_color)
            p.drawRoundedRect(QtCore.QRectF(a.x() - 13, a.y() - 13, 26, 26), 3, 3)
        if g.state != 'running':
            messages = {'ready': 'Старт', 'paused': 'Пауза',
                        'lost': 'Гру завершено', 'won': 'Поле заповнено!'}
            p.fillRect(0, 0, w, h, QtGui.QColor(14, 14, 14, 185))
            p.setPen(QtGui.QColor('#ffffff'))
            font = QtGui.QFont('Arial'); font.setPixelSize(30); font.setBold(True)
            p.setFont(font)
            if g.state == 'lost':
                p.drawText(QtCore.QRectF(0, h / 2 - 42, w, 45), QtCore.Qt.AlignCenter, messages[g.state])
                font.setPixelSize(17); font.setBold(False); p.setFont(font)
                p.setPen(QtGui.QColor('#cccccc'))
                p.drawText(QtCore.QRectF(0, h / 2 + 6, w, 30), QtCore.Qt.AlignCenter, g.reason)
            else:
                p.drawText(QtCore.QRectF(0, h / 2 - 23, w, 46), QtCore.Qt.AlignCenter, messages[g.state])
        p.end()


class Window(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi(str(Path(__file__).resolve().with_name('snake.ui')), self)
        self.settings = QtCore.QSettings('Nazaruk', 'Snake')
        self.record = self.settings.value('record', 0, type=int)
        self.game = Game()
        self.board = Board(self.game)
        self.boardLayout.addWidget(self.board)
        self.interval = SPEEDS[1]
        self.accumulator = 0.0
        self.clock = QtCore.QElapsedTimer()
        self.clock.start()
        self.timer = QtCore.QTimer(self)
        self.timer.setTimerType(QtCore.Qt.PreciseTimer)
        self.timer.timeout.connect(self.frame)
        self.speed.setCurrentIndex(1)
        self.speed.currentIndexChanged.connect(self.change_speed)
        self.start_button.clicked.connect(self.new_game)
        self.pause_button.clicked.connect(self.pause)
        for key, tip in (('portal', 'Портали'),
                         ('arrows', 'Потоки — примусовий поворот'),
                         ('gold', 'Золота їжа — 5 очок'),
                         ('ice', 'Лід — рух без поворотів')):
            button = getattr(self, key + '_symbol')
            button.setIcon(QtGui.QIcon(self.feature_icon(key)))
            button.setIconSize(QtCore.QSize(30, 30))
            button.setCursor(QtCore.Qt.PointingHandCursor)
            button.setFocusPolicy(QtCore.Qt.NoFocus)
            button.setToolTip(tip + ' — вимкнено')
            button.toggled.connect(lambda enabled, k=key, t=tip: self.toggle_feature(k, t, enabled))
        self.color_button.clicked.connect(self.choose_color)
        self.pause_button.setEnabled(False)
        view = QtWidgets.QListView(self.speed)
        view.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.speed.setView(view)
        # Do not change the native popup's window flags: on some platforms
        # this can interfere with clicks and transient windows.
        view.setStyleSheet('QListView { background: #292929; border: 1px solid #555555; padding: 0; color: #eeeeee; selection-background-color: #e7e7e7; selection-color: #151515; }')
        self.setFocusPolicy(QtCore.Qt.StrongFocus)
        for widget in (self.speed, self.start_button, self.pause_button,
                       self.color_button):
            widget.setFocusPolicy(QtCore.Qt.NoFocus)
        self.shortcuts = []
        for key in (QtCore.Qt.Key_Space, QtCore.Qt.Key_Escape):
            shortcut = QtWidgets.QShortcut(QtGui.QKeySequence(key), self)
            shortcut.setContext(QtCore.Qt.WindowShortcut)
            shortcut.setAutoRepeat(False)
            shortcut.activated.connect(self.pause)
            self.shortcuts.append(shortcut)
        saved = QtGui.QColor(self.settings.value('color', COLORS[0][1], type=str))
        self.set_color(saved if saved.isValid() else QtGui.QColor(COLORS[0][1]))
        self.refresh_score()
        self.timer.start(16)
        screen = QtWidgets.QApplication.primaryScreen().availableGeometry()
        self.resize(min(1120, screen.width() - 40), min(820, screen.height() - 60))
        self.setFocus()

    def refresh_score(self):
        self.score_label.setText(f'Очки: {self.game.score}')
        if self.game.score > self.record:
            self.record = self.game.score
            self.settings.setValue('record', self.record)
            self.settings.sync()
        self.record_label.setText(f'Рекорд: {self.record}')

    def feature_icon(self, key, enabled=False):
        # All symbols use the same 32-unit grid and rounded outline.
        pix = QtGui.QPixmap(72, 72)
        pix.fill(QtCore.Qt.transparent)
        pix.setDevicePixelRatio(2)
        p = QtGui.QPainter(pix)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.scale(36 / 32, 36 / 32)
        p.setOpacity(1.0 if enabled else 0.42)
        p.setPen(QtGui.QPen(QtGui.QColor({'portal':'#b9a0ef', 'arrows':'#79cbb2', 'gold':'#f1cf65', 'ice':'#76b9df'}[key]), 1.9,
                            QtCore.Qt.SolidLine, QtCore.Qt.RoundCap,
                            QtCore.Qt.RoundJoin))
        p.setBrush(QtCore.Qt.NoBrush)

        def line(x1, y1, x2, y2):
            p.drawLine(QtCore.QPointF(x1, y1), QtCore.QPointF(x2, y2))

        def path(points):
            p.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(x, y) for x, y in points]))

        if key == 'portal':
            p.drawEllipse(QtCore.QRectF(3, 5, 8, 22))
            p.drawEllipse(QtCore.QRectF(21, 5, 8, 22))
            line(10, 16, 22, 16)
            path([(17, 11), (22, 16), (17, 21)])
        elif key == 'arrows':
            # A right-angle turn, matching the forced-direction mechanic.
            path([(5, 26), (5, 16), (26, 16)])
            path([(19, 9), (26, 16), (19, 23)])
            path([(11, 7), (11, 10), (15, 10)])
        elif key == 'gold':
            path([(3, 12), (9, 5), (23, 5), (29, 12), (16, 28), (3, 12)])
            line(3, 12, 29, 12)
            path([(9, 5), (11, 12), (16, 28), (21, 12), (23, 5)])
        elif key == 'ice':
            # Six symmetrical branches with identical stroke weight.
            for angle in range(0, 360, 60):
                p.save()
                p.translate(16, 16)
                p.rotate(angle)
                line(0, 0, 0, -13)
                path([(-4, -9), (0, -5), (4, -9)])
                p.restore()
        p.end()
        return pix

    def toggle_feature(self, key, tip, enabled):
        button = getattr(self, key + '_symbol')
        button.setIcon(QtGui.QIcon(self.feature_icon(key, enabled)))
        button.setToolTip(tip + (' — увімкнено' if enabled else ' — вимкнено'))
        if key == 'portal':
            self.change_portals(enabled)
        else:
            self.change_feature(key, enabled)

    def change_feature(self, key, enabled):
        self.game.set_feature(key, enabled)
        self.board.update()
        self.setFocus()

    def change_portals(self, enabled):
        self.game.set_portals(enabled)
        self.board.update()
        self.setFocus()

    def change_speed(self, index):
        self.accumulator *= SPEEDS[index] / self.interval
        self.interval = SPEEDS[index]
        self.setFocus()

    def new_game(self):
        self.game.reset()
        self.game.state = 'running'
        self.accumulator = 0.0
        self.board.fraction = 1.0
        self.clock.restart()
        self.start_button.setText('Нова гра')
        self.pause_button.setText('Пауза')
        self.pause_button.setEnabled(True)
        self.refresh_score()
        self.board.update()
        self.setFocus()

    def frame(self):
        dt = min(self.clock.restart(), 100)
        g = self.game
        if g.state != 'running':
            return
        # One 60 FPS timer drives both simulation and interpolation. Pause
        # freezes the simulation clock, including portal animations.
        self.accumulator += dt
        g.update_events(dt)
        while self.accumulator >= self.interval and g.state == 'running':
            self.accumulator -= self.interval
            g.step()
        self.board.fraction = min(1.0, self.accumulator / self.interval)
        if g.state != 'running':
            self.board.fraction = 1.0
            self.pause_button.setEnabled(False)
        self.refresh_score()
        self.board.update()

    def pause(self):
        if self.game.state in ('ready', 'lost', 'won'):
            self.new_game()
            return
        if self.game.state == 'running':
            self.game.state = 'paused'
            self.pause_button.setText('Продовжити')
        elif self.game.state == 'paused':
            self.game.state = 'running'
            self.clock.restart()
            self.pause_button.setText('Пауза')
        self.board.update()
        self.setFocus()

    def color_icon(self, color):
        pix = QtGui.QPixmap(22, 22)
        pix.fill(QtCore.Qt.transparent)
        p = QtGui.QPainter(pix)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setPen(QtGui.QPen(QtGui.QColor('#888888'), 1))
        p.setBrush(color)
        p.drawEllipse(2, 2, 18, 18)
        p.end()
        return QtGui.QIcon(pix)

    def set_color(self, color):
        self.board.color = color
        self.game.set_color(color.name())
        self.color_button.setIcon(self.color_icon(color))
        self.settings.setValue('color', color.name())
        self.board.update()

    def choose_color(self):
        if self.game.state == 'running':
            self.pause()
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle('Колір змійки')
        dialog.setModal(True)
        dialog.setStyleSheet(self.styleSheet())
        layout = QtWidgets.QVBoxLayout(dialog)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        title = QtWidgets.QLabel('Оберіть колір')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)
        grid = QtWidgets.QGridLayout()
        grid.setSpacing(8)
        layout.addLayout(grid)

        def select(color):
            self.set_color(color)
            dialog.accept()

        for i, (name, value) in enumerate(COLORS):
            color = QtGui.QColor(value)
            button = QtWidgets.QPushButton(self.color_icon(color), name, dialog)
            button.setIconSize(QtCore.QSize(24, 24))
            button.setMinimumWidth(130)
            if color.name() == self.board.color.name():
                button.setStyleSheet('border: 2px solid #eeeeee;')
            button.clicked.connect(lambda checked=False, c=color: select(c))
            grid.addWidget(button, i // 2, i % 2)

        def custom():
            color = QtWidgets.QColorDialog.getColor(
                self.board.color, dialog, 'Власний колір',
                QtWidgets.QColorDialog.DontUseNativeDialog)
            if color.isValid():
                select(color)

        custom_button = QtWidgets.QPushButton('Власний колір…', dialog)
        custom_button.clicked.connect(custom)
        layout.addWidget(custom_button)
        close = QtWidgets.QPushButton('Закрити', dialog)
        close.clicked.connect(dialog.reject)
        layout.addWidget(close)
        dialog.exec_()
        self.setFocus()

    def keyPressEvent(self, event):
        directions = {QtCore.Qt.Key_Up: (0, -1), QtCore.Qt.Key_W: (0, -1),
                      QtCore.Qt.Key_Down: (0, 1), QtCore.Qt.Key_S: (0, 1),
                      QtCore.Qt.Key_Left: (-1, 0), QtCore.Qt.Key_A: (-1, 0),
                      QtCore.Qt.Key_Right: (1, 0), QtCore.Qt.Key_D: (1, 0)}
        local = {'ц': (0, -1), 'і': (0, 1), 'ф': (-1, 0), 'в': (1, 0)}
        direction = directions.get(event.key()) or local.get(event.text().lower())
        if direction is not None:
            if self.game.state == 'running':
                self.game.turn(direction)
            event.accept()
        elif event.key() in (QtCore.Qt.Key_Space, QtCore.Qt.Key_Escape):
            if not event.isAutoRepeat():
                self.pause()
            event.accept()
        else:
            super().keyPressEvent(event)


if __name__ == '__main__':
    app = QtWidgets.QApplication([])
    app.setStyle('Fusion')
    palette = QtGui.QPalette()
    for role, value in [(QtGui.QPalette.Window, '#191919'), (QtGui.QPalette.WindowText, '#eeeeee'),
                        (QtGui.QPalette.Base, '#292929'), (QtGui.QPalette.AlternateBase, '#333333'),
                        (QtGui.QPalette.Text, '#eeeeee'), (QtGui.QPalette.Button, '#292929'),
                        (QtGui.QPalette.ButtonText, '#eeeeee'), (QtGui.QPalette.Highlight, '#eeeeee'),
                        (QtGui.QPalette.HighlightedText, '#151515')]:
        palette.setColor(role, QtGui.QColor(value))
    app.setPalette(palette)
    window = Window()
    window.show()
    app.exec_()
