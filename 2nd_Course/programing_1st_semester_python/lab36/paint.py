import json
import copy
import math
from tkinter import *
from tkinter import ttk, messagebox, filedialog, colorchooser

BG = '#171616'
PANEL = '#232020'
ACCENT = '#FF5555'
FG = '#F1F1F1'
MUTED = '#B8BEC9'
PAPER = '#FFFFFF'

root = Tk()
root.title('Назарук — Малювалка')
root.geometry('1100x740')
root.minsize(850, 550)
root.configure(bg=BG)
style = ttk.Style()
style.theme_use('clam')
style.configure('TFrame', background=PANEL)
style.configure('Page.TFrame', background=BG)
style.configure('TLabel', background=PANEL, foreground=FG, font=('Arial', 11))
style.configure('Title.TLabel', foreground=ACCENT, font=('Arial', 22, 'bold'))
style.configure('Muted.TLabel', foreground=MUTED, font=('Arial', 10))
style.configure('TButton', background=PANEL, foreground=FG, padding=7, font=('Arial', 10))
style.map('TButton', background=[('active', ACCENT)], foreground=[('active', BG)])
style.configure('TRadiobutton', background=PANEL, foreground=FG)
style.map('TRadiobutton', background=[('active', PANEL)], foreground=[('active', ACCENT)])
style.configure('TCheckbutton', background=PANEL, foreground=FG)
style.map('TCheckbutton', background=[('active', PANEL)], foreground=[('active', ACCENT)])
style.configure('Horizontal.TScale', background=PANEL, troughcolor=BG)
style.configure('TProgressbar', background=ACCENT, troughcolor=BG, bordercolor=PANEL)

icon = PhotoImage(width=32, height=32)
icon.put(BG, to=(0, 0, 32, 32))
for i in range(5, 25):
    icon.put(ACCENT, to=(i, 29-i, i+4, 33-i))
icon.put(FG, to=(22, 4, 27, 9))
root.iconphoto(True, icon)

# Кожен стан містить незалежні фігури: тип, координати, кольори і товщину.
# Історія станів одночасно забезпечує Undo/Redo та відтворення.
objects = []
history = [[]]
position = 0
saved_document = {'history': [[]], 'position': 0}
filepath = ''
selected = None
drag = None
preview = None
playing = False
paused = False
replay_job = None
replay_frames = []
replay_index = 0
replay_state = []

names = {'pen': 'Пензель', 'line': 'Лінія', 'rectangle': 'Прямокутник',
         'oval': 'Овал', 'triangle': 'Трикутник'}
tool = StringVar(value='pen')
color = StringVar(value=ACCENT)
filled = BooleanVar(value=False)
width = DoubleVar(value=3)
size = DoubleVar(value=100)
speed = DoubleVar(value=1)
status = StringVar(value='Готово')
filename = StringVar(value='Новий малюнок')
statistics = StringVar()
play_label = StringVar(value='Живий малюнок')
speed_label = StringVar(value='1.0×')
progress = DoubleVar(value=0)

header = ttk.Frame(root, padding=(16, 10))
header.pack(fill=X)
ttk.Label(header, text='Малювалка', style='Title.TLabel').pack(side=LEFT)
ttk.Label(header, textvariable=filename, style='Muted.TLabel').pack(side=RIGHT)
bar = ttk.Frame(root, padding=(10, 5))
bar.pack(fill=X, pady=(1, 8))
footer = ttk.Frame(root, padding=(12, 8))
footer.pack(side=BOTTOM, fill=X)
ttk.Label(footer, textvariable=status, style='Muted.TLabel').pack(side=LEFT)
ttk.Label(footer, textvariable=statistics, style='Muted.TLabel').pack(side=RIGHT)
replay_panel = ttk.Frame(root, padding=(12, 8))
replay_panel.pack(side=BOTTOM, fill=X, padx=12, pady=(0, 8))
body = ttk.Frame(root, style='Page.TFrame')
body.pack(fill=BOTH, expand=True, padx=12, pady=(0, 8))
side = ttk.Frame(body, padding=12, width=210)
side.pack(side=LEFT, fill=Y, padx=(0, 8))
side.pack_propagate(False)
canvas = Canvas(body, bg=PAPER, highlightthickness=0, cursor='crosshair')
canvas.pack(side=LEFT, fill=BOTH, expand=True)


def document():
    return {'history': history, 'position': position}


def update_status():
    name = filepath.replace('\\', '/').split('/')[-1] if filepath else 'Новий малюнок'
    filename.set(name + (' *' if document() != saved_document else ''))
    statistics.set(f'Об’єктів: {len(objects)}   |   Дій: {position}')


def draw_object(obj, tag):
    coords = obj['coords']
    options = {'width': obj['width'], 'tags': (tag, 'art')}
    kind = obj['type']
    if kind in ('pen', 'line'):
        return canvas.create_line(*coords, fill=obj['color'], capstyle=ROUND,
                                  joinstyle=ROUND, **options)
    options.update(fill=obj['fill'], outline=obj['color'])
    if kind == 'rectangle':
        return canvas.create_rectangle(*coords, **options)
    if kind == 'oval':
        return canvas.create_oval(*coords, **options)
    return canvas.create_polygon(*coords, **options)


def render(state=None):
    canvas.delete('all')
    current = objects if state is None else state
    for i, obj in enumerate(current):
        draw_object(obj, f'obj{i}')
    if state is None and selected is not None and selected < len(objects):
        bounds = canvas.bbox(f'obj{selected}')
        if bounds:
            x1, y1, x2, y2 = bounds
            canvas.create_rectangle(x1-4, y1-4, x2+4, y2+4, outline=ACCENT,
                                    dash=(4, 3), tags='selection')


def refresh():
    render()
    object_list.delete(0, END)
    for i, obj in enumerate(objects):
        object_list.insert(END, f'{i+1}. {names[obj["type"]]}')
    if selected is not None and selected < len(objects):
        object_list.selection_set(selected)
    update_status()


def commit():
    global position, history
    if objects != history[position]:
        history = history[:position+1] + [copy.deepcopy(objects)]
        position += 1
    refresh()


def editable():
    if playing:
        status.set('Спочатку зупиніть відтворення')
        return False
    return True


def choose_tool():
    global selected
    if not editable():
        return
    if tool.get() != 'select':
        selected = None
    canvas.config(cursor='arrow' if tool.get() == 'select' else 'crosshair')
    refresh()


def select_object(index):
    global selected
    selected = index
    tool.set('select')
    canvas.config(cursor='arrow')
    refresh()


def list_selected(event=None):
    if editable() and object_list.curselection():
        select_object(object_list.curselection()[0])


def shape_coords(kind, x, y, a, b):
    if kind == 'triangle':
        return [(x+a)/2, y, a, b, x, b]
    return [x, y, a, b]


def mouse_down(event):
    global drag, preview, selected
    if not editable():
        return
    x, y = event.x, event.y
    kind = tool.get()
    if kind == 'select':
        hits = canvas.find_overlapping(x-4, y-4, x+4, y+4)
        selected = None
        for item in reversed(hits):
            for tag in canvas.gettags(item):
                if tag.startswith('obj'):
                    selected = int(tag[3:])
                    break
            if selected is not None:
                break
        drag = (x, y)
        refresh()
        return
    selected = None
    drag = (x, y)
    preview = {'type': kind, 'coords': shape_coords(kind, x, y, x+1, y+1),
               'color': color.get(), 'fill': color.get() if filled.get() else '',
               'width': max(1, round(width.get()))}
    render()
    draw_object(preview, 'preview')


def mouse_move(event):
    global drag
    if not editable() or drag is None:
        return
    x, y = event.x, event.y
    if preview is not None:
        if preview['type'] == 'pen':
            preview['coords'].extend([x, y])
        else:
            preview['coords'] = shape_coords(preview['type'], *drag, x, y)
        canvas.delete('preview')
        draw_object(preview, 'preview')
    elif selected is not None:
        dx, dy = x-drag[0], y-drag[1]
        coords = objects[selected]['coords']
        objects[selected]['coords'] = [v + (dx if i % 2 == 0 else dy) for i, v in enumerate(coords)]
        drag = (x, y)
        render()


def mouse_up(event):
    global drag, preview
    if drag is None or not editable():
        return
    mouse_move(event)
    if preview is not None:
        objects.append(preview)
        preview = None
    drag = None
    commit()


canvas.bind('<Button-1>', mouse_down)
canvas.bind('<B1-Motion>', mouse_move)
canvas.bind('<ButtonRelease-1>', mouse_up)


def require_selection():
    if not editable():
        return False
    if selected is None:
        messagebox.showwarning('Увага', 'Спочатку виберіть фігуру.', parent=root)
        return False
    return True


def choose_color():
    if not editable():
        return
    value = colorchooser.askcolor(color=color.get(), parent=root)[1]
    if value:
        color.set(value)
        swatch.config(bg=value)


def recolor():
    if require_selection():
        objects[selected]['color'] = color.get()
        canvas.itemconfigure(f'obj{selected}', **({'fill': color.get()} if objects[selected]['type'] in ('pen', 'line') else {'outline': color.get()}))
        commit()


def fill_object():
    if require_selection():
        obj = objects[selected]
        if obj['type'] in ('pen', 'line'):
            messagebox.showinfo('Заливка', 'Лінії не мають внутрішньої області.', parent=root)
            return
        obj['fill'] = color.get() if filled.get() else ''
        canvas.itemconfigure(f'obj{selected}', fill=obj['fill'])
        commit()


def apply_width():
    if require_selection():
        objects[selected]['width'] = max(1, round(width.get()))
        canvas.itemconfigure(f'obj{selected}', width=objects[selected]['width'])
        commit()


def resize_selected():
    if not require_selection():
        return
    obj = objects[selected]
    coords = obj['coords']
    cx = (min(coords[::2])+max(coords[::2]))/2
    cy = (min(coords[1::2])+max(coords[1::2]))/2
    factor = size.get()/100
    obj['coords'] = [(cx if i%2 == 0 else cy) + (v-(cx if i%2 == 0 else cy))*factor for i,v in enumerate(coords)]
    canvas.coords(f'obj{selected}', *obj['coords'])
    size.set(100)
    size_label.set("Розмір: 100%")
    commit()


def delete_object():
    global selected
    if require_selection():
        canvas.delete(f'obj{selected}')
        objects.pop(selected)
        selected = None
        commit()


def clear_canvas():
    global selected
    if editable() and objects and messagebox.askokcancel('Очищення', 'Видалити всі фігури?', parent=root):
        objects.clear()
        selected = None
        commit()


def undo():
    global position, objects, selected
    if editable() and position > 0:
        position -= 1
        objects = copy.deepcopy(history[position])
        selected = None
        refresh()
    elif not playing:
        status.set('Немає дій для скасування')


def redo():
    global position, objects, selected
    if editable() and position < len(history)-1:
        position += 1
        objects = copy.deepcopy(history[position])
        selected = None
        refresh()
    elif not playing:
        status.set('Немає дій для повторення')


def save_file(save_as=False):
    global filepath, saved_document
    if not editable():
        return False
    path = filepath
    if save_as or not path:
        path = filedialog.asksaveasfilename(parent=root, defaultextension='.json', filetypes=[('Малюнок JSON', '*.json')])
    if not path:
        return False
    while True:
        try:
            with open(path, 'w', encoding='utf-8') as file:
                json.dump({'version': 1, **document()}, file, ensure_ascii=False)
            break
        except OSError as error:
            if not messagebox.askretrycancel('Помилка збереження', str(error), parent=root):
                return False
    filepath = path
    saved_document = copy.deepcopy(document())
    update_status()
    status.set('Малюнок та історію збережено')
    return True


def confirm_changes():
    if document() == saved_document:
        return True
    answer = messagebox.askyesnocancel('Незбережені зміни', 'Зберегти малюнок перед продовженням?', parent=root)
    return False if answer is None else save_file() if answer else True


def load_document(states, index, path):
    global history, position, objects, filepath, saved_document, selected, drag, preview
    history, position, filepath = states, index, path
    objects = copy.deepcopy(history[position])
    selected = drag = preview = None
    saved_document = copy.deepcopy(document())
    refresh()


def new_file():
    if editable() and confirm_changes():
        load_document([[]], 0, '')
        status.set('Створено новий малюнок')


def validate(data):
    if not isinstance(data, dict) or data.get('version') != 1:
        raise ValueError('Невідомий формат файлу')
    states, index = data['history'], data['position']
    if not isinstance(states, list) or not states or states[0] != [] or type(index) is not int or not 0 <= index < len(states):
        raise ValueError('Некоректна історія')
    for state in states:
        if not isinstance(state, list):
            raise ValueError('Некоректний стан')
        for obj in state:
            kind = obj['type']
            coords = obj['coords']
            if kind not in names or not isinstance(coords, list) or len(coords) < 4 or len(coords)%2 or (kind == 'triangle' and len(coords) != 6) or (kind in ('line','rectangle','oval') and len(coords) != 4):
                raise ValueError('Некоректна фігура')
            if any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e7 for v in coords):
                raise ValueError('Некоректні координати')
            if type(obj['width']) not in (int,float) or not 1 <= obj['width'] <= 100:
                raise ValueError('Некоректна товщина')
            root.winfo_rgb(obj['color'])
            if obj['fill'] != '':
                root.winfo_rgb(obj['fill'])
    return states, index


def open_file():
    if not editable() or not confirm_changes():
        return
    path = filedialog.askopenfilename(parent=root, filetypes=[('Малюнок JSON', '*.json'), ('Усі файли', '*')])
    if not path:
        return
    try:
        with open(path, 'r', encoding='utf-8') as file:
            states, index = validate(json.load(file))
    except (OSError, ValueError, KeyError, TypeError, TclError, OverflowError) as error:
        messagebox.showerror('Помилка відкриття', str(error), parent=root)
        return
    load_document(states, index, path)
    status.set('Малюнок відкрито')


def export_file():
    if not editable():
        return
    path = filedialog.asksaveasfilename(parent=root, defaultextension='.ps', filetypes=[('PostScript', '*.ps')])
    if not path:
        return
    try:
        canvas.delete('selection')
        canvas.postscript(file=path, colormode='color')
        messagebox.showinfo('Експорт', 'Зображення експортовано у PostScript.', parent=root)
    except (OSError, TclError) as error:
        messagebox.showerror('Помилка експорту', str(error), parent=root)
    finally:
        render()

# Живий малюнок: кожен новий штрих відтворюється частинами,
# а редагування та видалення — у порядку їх виконання.
def build_frames():
    frames = []
    for i in range(1, position+1):
        before, after = history[i-1], history[i]
        if len(after) == len(before)+1 and after[:-1] == before:
            obj = after[-1]
            coords = obj['coords']
            if obj['type'] == 'pen':
                # Обмежуємо кількість кадрів довгого штриха.
                step = max(2, 2*math.ceil(len(coords)/240))
                for end in range(4, len(coords), step):
                    frames.append((i, end, 20))
            else:
                for part in range(1, 9):
                    frames.append((i, -part, 20))
        frames.append((i, 0, 170))
    return frames


def replay_tick():
    global replay_index, replay_job, replay_state
    replay_job = None
    if not playing or paused:
        return
    if replay_index >= len(replay_frames):
        stop_replay('Відтворення завершено')
        return
    i, part, delay = replay_frames[replay_index]
    if part:
        state = history[i]
        obj = dict(state[-1])
        coords = obj['coords']
        if part > 0:
            obj['coords'] = coords[:part]
        else:
            t = -part/9
            x, y = coords[0], coords[1]
            obj['coords'] = [x+(v-x)*t if j%2 == 0 else y+(v-y)*t for j,v in enumerate(coords)]
        replay_state = state[:-1] + [obj]
    else:
        replay_state = history[i]
    render(replay_state)
    replay_index += 1
    progress.set(100*replay_index/len(replay_frames))
    play_label.set(f'Відтворення: {i}/{position} дій')
    replay_job = root.after(max(1, round(delay/speed.get())), replay_tick)


def start_replay():
    global playing, paused, replay_frames, replay_index, replay_state
    if playing:
        if paused:
            toggle_pause()
        return
    if position == 0:
        messagebox.showinfo('Живий малюнок', 'Спочатку намалюйте щось.', parent=root)
        return
    replay_frames = build_frames()
    replay_index = 0
    replay_state = []
    playing, paused = True, False
    progress.set(0)
    render([])
    status.set('Режим відтворення — редагування заблоковано')
    replay_tick()


def toggle_pause():
    global paused, replay_job
    if not playing:
        return
    paused = not paused
    if paused:
        if replay_job is not None:
            root.after_cancel(replay_job)
            replay_job = None
        pause_button.config(text='Продовжити')
        play_label.set('Пауза')
    else:
        pause_button.config(text='Пауза')
        replay_tick()


def stop_replay(text='Відтворення зупинено'):
    global playing, paused, replay_job
    if not playing:
        return
    if replay_job is not None:
        root.after_cancel(replay_job)
        replay_job = None
    playing = paused = False
    pause_button.config(text='Пауза')
    progress.set(100 if text == 'Відтворення завершено' else 0)
    play_label.set('Живий малюнок')
    status.set(text)
    refresh()


def close_program():
    stop_replay()
    if confirm_changes():
        root.destroy()


def about_program():
    window = Toplevel(root)
    window.title('Про програму')
    window.geometry('390x340')
    window.resizable(False, False)
    window.configure(bg=PANEL)
    window.transient(root)
    logo = Canvas(window, width=110, height=110, bg=PANEL, highlightthickness=0)
    logo.pack(pady=(15, 5))
    logo.create_line(25, 85, 81, 29, fill=ACCENT, width=20, capstyle=ROUND)
    logo.create_polygon(15, 95, 20, 73, 38, 90, fill=FG)
    logo.create_line(65, 21, 88, 44, fill=FG, width=6)
    ttk.Label(window, text='Малювалка', style='Title.TLabel').pack()
    ttk.Label(window, text='Графічний редактор • Версія 1.0').pack(pady=5)
    ttk.Label(window, text='Розробник: Назарук Максим').pack(pady=4)
    ttk.Label(window, text='Дата розробки: 03.12.2026', style='Muted.TLabel').pack(pady=4)
    ttk.Button(window, text='Закрити', command=window.destroy).pack(pady=14)


def button(parent, text, command):
    ttk.Button(parent, text=text, command=command).pack(fill=X, pady=2)


for label, command in [('Новий', new_file), ('Відкрити', open_file), ('Зберегти', save_file), ('Скасувати', undo), ('Повторити', redo), ('Видалити', delete_object), ('Очистити', clear_canvas)]:
    ttk.Button(bar, text=label, command=command).pack(side=LEFT, padx=3)

ttk.Label(side, text='ІНСТРУМЕНТИ', style='Muted.TLabel').pack(anchor=W)
for value, label in [('select', 'Вибір / переміщення'), *names.items()]:
    ttk.Radiobutton(side, text=label, value=value, variable=tool, command=choose_tool).pack(anchor=W)
color_row = ttk.Frame(side)
color_row.pack(fill=X, pady=(7, 0))
swatch = Label(color_row, bg=color.get(), width=3)
swatch.pack(side=LEFT, padx=(0, 5))
ttk.Button(color_row, text='Колір', command=choose_color).pack(side=LEFT, fill=X, expand=True)
ttk.Checkbutton(side, text='Заливка', variable=filled).pack(anchor=W)
width_label = StringVar(value='Товщина: 3 px')
ttk.Label(side, textvariable=width_label, style='Muted.TLabel').pack(anchor=W)
ttk.Scale(side, from_=1, to=30, variable=width, command=lambda v: width_label.set(f'Товщина: {round(float(v))} px')).pack(fill=X)
button(side, 'Застосувати товщину', apply_width)
row = ttk.Frame(side)
row.pack(fill=X)
ttk.Button(row, text='Контур', command=recolor).pack(side=LEFT, fill=X, expand=True)
ttk.Button(row, text='Заливка', command=fill_object).pack(side=LEFT, fill=X, expand=True)
size_label = StringVar(value='Розмір: 100%')
ttk.Label(side, textvariable=size_label, style='Muted.TLabel').pack(anchor=W, pady=(4, 0))
ttk.Scale(side, from_=25, to=200, variable=size, command=lambda v: size_label.set(f'Розмір: {round(float(v))}%')).pack(fill=X)
button(side, 'Змінити розмір', resize_selected)
ttk.Label(side, text='ОБ’ЄКТИ', style='Muted.TLabel').pack(anchor=W, pady=(7, 2))
list_frame = ttk.Frame(side)
list_frame.pack(fill=BOTH, expand=True)
object_list = Listbox(list_frame, bg=BG, fg=FG, selectbackground=ACCENT, selectforeground=BG, relief=FLAT, highlightthickness=0, exportselection=False, height=3)
object_list.pack(side=LEFT, fill=BOTH, expand=True)
scroll = ttk.Scrollbar(list_frame, command=object_list.yview)
scroll.pack(side=RIGHT, fill=Y)
object_list.config(yscrollcommand=scroll.set)
object_list.bind('<<ListboxSelect>>', list_selected)

# Панель відтворення.
ttk.Label(replay_panel, textvariable=play_label, foreground=ACCENT, font=('Arial', 12, 'bold')).pack(side=LEFT, padx=(0, 12))
ttk.Button(replay_panel, text='Відтворити', command=start_replay).pack(side=LEFT, padx=2)
pause_button = ttk.Button(replay_panel, text='Пауза', command=toggle_pause)
pause_button.pack(side=LEFT, padx=2)
ttk.Button(replay_panel, text='Стоп', command=stop_replay).pack(side=LEFT, padx=2)
ttk.Label(replay_panel, textvariable=speed_label).pack(side=RIGHT, padx=(4, 0))
ttk.Scale(replay_panel, from_=0.25, to=4, variable=speed, length=110, command=lambda v: speed_label.set(f'{float(v):.2f}×')).pack(side=RIGHT)
ttk.Progressbar(replay_panel, variable=progress, maximum=100).pack(side=LEFT, fill=X, expand=True, padx=12)

menu_options = dict(tearoff=0, bg=PANEL, fg=FG, activebackground=ACCENT, activeforeground=BG, font=('Arial', 11))
main_menu = Menu(root, **menu_options)
for title, entries in [
    ('Файл', [('Новий', new_file, 'Ctrl+N'), ('Відкрити...', open_file, 'Ctrl+O'), ('Зберегти', save_file, 'Ctrl+S'), ('Зберегти як...', lambda: save_file(True), 'Ctrl+Shift+S'), ('Експорт PostScript...', export_file, ''), ('Вихід', close_program, '')]),
    ('Редагування', [('Скасувати', undo, 'Ctrl+Z'), ('Повторити', redo, 'Ctrl+Y'), ('Видалити фігуру', delete_object, 'Delete'), ('Очистити полотно', clear_canvas, '')]),
    ('Фігура', [('Колір...', choose_color, ''), ('Змінити контур', recolor, ''), ('Змінити заливку', fill_object, ''), ('Змінити товщину', apply_width, ''), ('Змінити розмір', resize_selected, '')]),
    ('Анімація', [('Відтворити', start_replay, ''), ('Пауза / продовжити', toggle_pause, ''), ('Зупинити', stop_replay, '')]),
    ('Довідка', [('Про програму', about_program, '')])]:
    menu = Menu(main_menu, **menu_options)
    for label, command, accelerator in entries:
        menu.add_command(label=label, command=command, accelerator=accelerator)
    main_menu.add_cascade(label=title, menu=menu)
root.config(menu=main_menu)


def shortcut(function):
    def action(event):
        function()
        return 'break'
    return action


for key, function in [('n', new_file), ('o', open_file), ('s', save_file), ('Shift-S', lambda: save_file(True)), ('z', undo), ('y', redo)]:
    root.bind('<Control-'+key+'>', shortcut(function))
root.bind('<Delete>', shortcut(delete_object))
root.protocol('WM_DELETE_WINDOW', close_program)
refresh()
root.mainloop()
