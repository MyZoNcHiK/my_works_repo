from tkinter import *
from tkinter import ttk, messagebox, filedialog, colorchooser
import re

BG = '#171616'
PANEL = '#232020'
ACCENT = '#FF5555'
FG = '#F1F1F1'
MUTED = '#B8BEC9'

root = Tk()
root.title('Назарук, ЛР 3.5, завдання 1')
root.geometry('1000x700')
root.minsize(680, 450)
root.configure(bg=BG)

icon = PhotoImage(width=32, height=32)
icon.put(BG, to=(0, 0, 32, 32))
icon.put(ACCENT, to=(6, 3, 26, 29))
for y in [9, 14, 19]:
    icon.put(FG, to=(10, y, 22, y + 2))
root.iconphoto(True, icon)

style = ttk.Style()
style.theme_use('clam')
style.configure('TFrame', background=PANEL)
style.configure('Page.TFrame', background=BG)
style.configure('TLabel', background=PANEL, foreground=FG, font=('Arial', 11))
style.configure('Title.TLabel', foreground=ACCENT, font=('Arial', 22, 'bold'))
style.configure('Muted.TLabel', foreground=MUTED, font=('Arial', 10))
style.configure('TButton', background=PANEL, foreground=FG, padding=7, font=('Arial', 10))
style.map('TButton', background=[('active', ACCENT)], foreground=[('active', BG)])
style.configure('TEntry', fieldbackground=BG, foreground=FG, insertcolor=FG, padding=6)
style.configure('TCheckbutton', background=PANEL, foreground=FG)
style.map('TCheckbutton', background=[('active', PANEL)], foreground=[('active', ACCENT)])
for direction in ['Vertical', 'Horizontal']:
    style.configure(direction + '.TScrollbar', background=PANEL, troughcolor=BG, arrowcolor=MUTED, bordercolor=BG)

filepath = ''
saved_text = ''
wrap_enabled = BooleanVar(value=True)
status = StringVar(value='Готово')
filename = StringVar(value='Новий документ')
statistics = StringVar()

header = ttk.Frame(root, padding=(16, 10))
header.pack(fill=X)
ttk.Label(header, text='Блокнот', style='Title.TLabel').pack(side=LEFT)
ttk.Label(header, textvariable=filename, style='Muted.TLabel').pack(side=RIGHT)

toolbar = ttk.Frame(root, padding=(10, 5))
toolbar.pack(fill=X, pady=(1, 8))

footer = ttk.Frame(root, padding=(12, 8))
footer.pack(side=BOTTOM, fill=X)
ttk.Label(footer, textvariable=status, style='Muted.TLabel').pack(side=LEFT)
ttk.Label(footer, textvariable=statistics, style='Muted.TLabel').pack(side=RIGHT)

body = ttk.Frame(root, style='Page.TFrame')
body.pack(fill=BOTH, expand=True, padx=12, pady=(0, 8))
body.columnconfigure(0, weight=1)
body.rowconfigure(0, weight=1)

editor = Text(body, bg=PANEL, fg=FG, insertbackground=ACCENT,
              selectbackground=ACCENT, selectforeground=BG,
              font=('Arial', 13), wrap='word', undo=True,
              relief=FLAT, highlightthickness=0, padx=18, pady=16)
editor.grid(row=0, column=0, sticky=NSEW)
ys = ttk.Scrollbar(body, orient='vertical', command=editor.yview)
ys.grid(row=0, column=1, sticky=NS)
xs = ttk.Scrollbar(body, orient='horizontal', command=editor.xview)
xs.grid(row=1, column=0, sticky=EW)
editor['yscrollcommand'] = ys.set
editor['xscrollcommand'] = xs.set


def get_text():
    return editor.get('1.0', 'end-1c')


def update_status(event=None):
    text = get_text()
    statistics.set(f'Слів: {len(text.split())}   |   Символів: {len(text)}   |   Рядків: {text.count(chr(10)) + 1}')
    name = filepath.replace('\\', '/').split('/')[-1] if filepath else 'Новий документ'
    filename.set(name + (' *' if text != saved_text else ''))


def modified(event=None):
    if editor.edit_modified():
        editor.edit_modified(False)
        update_status()


def save_file(save_as=False):
    global filepath, saved_text
    path = filepath
    if save_as or not path:
        path = filedialog.asksaveasfilename(parent=root, title='Зберегти документ',
                                            defaultextension='.txt', filetypes=[('Текстові файли', '*.txt'), ('Усі файли', '*')])
    if not path:
        return False
    while True:
        try:
            with open(path, 'w', encoding='utf-8') as file:
                file.write(get_text())
            break
        except (OSError, UnicodeError) as error:
            if not messagebox.askretrycancel('Помилка збереження', str(error), parent=root):
                return False
    filepath = path
    saved_text = get_text()
    update_status()
    status.set('Документ збережено')
    return True


def save_as_file():
    save_file(True)


def confirm_changes():
    if get_text() == saved_text:
        return True
    answer = messagebox.askyesnocancel('Незбережені зміни', 'Зберегти зміни перед продовженням?', parent=root)
    if answer is None:
        return False
    if answer:
        return save_file()
    return True


def load_text(text, path):
    global filepath, saved_text
    editor.delete('1.0', END)
    editor.insert('1.0', text)
    editor.edit_reset()
    editor.edit_modified(False)
    filepath = path
    saved_text = text
    update_status()
    editor.focus()


def new_file():
    if confirm_changes():
        load_text('', '')
        status.set('Створено документ')


def open_file():
    if not confirm_changes():
        return
    path = filedialog.askopenfilename(parent=root, title='Відкрити документ', filetypes=[('Текстові файли', '*.txt'), ('Усі файли', '*')])
    if not path:
        return
    try:
        with open(path, 'r', encoding='utf-8') as file:
            text = file.read()
    except (OSError, UnicodeError) as error:
        messagebox.showerror('Помилка відкриття', str(error), parent=root)
        return
    load_text(text, path)
    status.set('Документ відкрито')


def close_program():
    if confirm_changes():
        root.destroy()


def selected_text():
    try:
        return editor.get('sel.first', 'sel.last')
    except TclError:
        messagebox.showwarning('Увага', 'Спочатку виділіть текст.', parent=root)
        return None


def copy_text():
    text = selected_text()
    if text is not None:
        root.clipboard_clear()
        root.clipboard_append(text)
        status.set('Текст скопійовано')


def delete_text():
    if selected_text() is not None:
        editor.delete('sel.first', 'sel.last')
        status.set('Виділений текст видалено')


def cut_text():
    text = selected_text()
    if text is not None:
        root.clipboard_clear()
        root.clipboard_append(text)
        editor.delete('sel.first', 'sel.last')
        status.set('Текст вирізано')


def paste_text():
    try:
        text = root.clipboard_get()
    except TclError:
        messagebox.showwarning('Буфер обміну', 'У буфері немає тексту.', parent=root)
        return
    if editor.tag_ranges('sel'):
        editor.delete('sel.first', 'sel.last')
    editor.insert(INSERT, text)
    status.set('Текст вставлено')


def clear_text():
    if get_text() and messagebox.askokcancel('Очищення', 'Видалити весь текст документа?', parent=root):
        editor.delete('1.0', END)


def select_all():
    editor.tag_add('sel', '1.0', 'end-1c')
    editor.focus()


def undo_text():
    try:
        editor.edit_undo()
    except TclError:
        status.set('Немає дій для скасування')


def redo_text():
    try:
        editor.edit_redo()
    except TclError:
        status.set('Немає дій для повторення')


def font_changed(font):
    editor['font'] = font


font_command = root.register(font_changed)


def select_font():
    root.tk.call('tk', 'fontchooser', 'configure', '-parent', root,
                 '-font', editor['font'], '-command', font_command)
    root.tk.call('tk', 'fontchooser', 'show')


def select_color():
    result = colorchooser.askcolor(initialcolor=editor['fg'], parent=root)
    if result[1]:
        editor['fg'] = result[1]


def change_wrap():
    editor['wrap'] = 'word' if wrap_enabled.get() else 'none'


def create_window(title, size):
    window = Toplevel(root)
    window.title(title)
    window.geometry(size)
    window.configure(bg=PANEL)
    window.transient(root)
    return window


def find_replace():
    window = create_window('Пошук і заміна', '420x250')
    frame = ttk.Frame(window, padding=16)
    frame.pack(fill=BOTH, expand=True)
    ttk.Label(frame, text='Знайти текст').pack(anchor=W)
    search_entry = ttk.Entry(frame)
    search_entry.pack(fill=X, pady=(4, 10))
    ttk.Label(frame, text='Замінити на').pack(anchor=W)
    replace_entry = ttk.Entry(frame)
    replace_entry.pack(fill=X, pady=(4, 10))

    def find_text():
        word = search_entry.get()
        if not word:
            messagebox.showwarning('Пошук', 'Введіть текст для пошуку.', parent=window)
            return
        index = editor.search(word, INSERT, stopindex=END)
        if not index:
            index = editor.search(word, '1.0', stopindex=END)
        if not index:
            messagebox.showinfo('Пошук', 'Збігів не знайдено.', parent=window)
            return
        end = f'{index}+{len(word)}c'
        editor.tag_remove('sel', '1.0', END)
        editor.tag_add('sel', index, end)
        editor.mark_set(INSERT, end)
        editor.see(index)
        editor.focus()

    def replace_all():
        word = search_entry.get()
        if not word:
            messagebox.showwarning('Заміна', 'Введіть текст для пошуку.', parent=window)
            return
        text = get_text()
        count = text.count(word)
        if count:
            editor.replace('1.0', 'end-1c', text.replace(word, replace_entry.get()))
        messagebox.showinfo('Заміна', f'Кількість замін: {count}', parent=window)

    ttk.Button(frame, text='Знайти далі', command=find_text).pack(side=LEFT, padx=(0, 6))
    ttk.Button(frame, text='Замінити всі', command=replace_all).pack(side=LEFT)
    search_entry.focus()


def analyze_text():
    words = re.findall(r"[^\W\d_]+(?:[’'ʼ-][^\W\d_]+)*", get_text().lower())
    if not words:
        messagebox.showwarning('Аналіз', 'Документ не містить слів.', parent=root)
        return
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    ranking = sorted(counts, key=counts.get, reverse=True)
    window = create_window('Блокнот — аналіз тексту', '460x450')
    frame = ttk.Frame(window, padding=18)
    frame.pack(fill=BOTH, expand=True)
    ttk.Label(frame, text='АНАЛІЗ ТЕКСТУ', style='Title.TLabel').pack(anchor=W)
    ttk.Label(frame, text=f'Слів: {len(words)}   |   Унікальних: {len(counts)}').pack(anchor=W, pady=(12, 4))
    ttk.Label(frame, text=f'Час читання: приблизно {len(words) / 200:.1f} хв', style='Muted.TLabel').pack(anchor=W)
    ttk.Label(frame, text='Найчастіші слова').pack(anchor=W, pady=(16, 5))
    panel = ttk.Frame(frame)
    panel.pack(fill=BOTH, expand=True)
    listing = Listbox(panel, bg=BG, fg=FG, font=('Arial', 12), selectbackground=ACCENT, selectforeground=BG, relief=FLAT, highlightthickness=0)
    scroll = ttk.Scrollbar(panel, orient='vertical', command=listing.yview)
    listing['yscrollcommand'] = scroll.set
    scroll.pack(side=RIGHT, fill=Y)
    listing.pack(side=LEFT, fill=BOTH, expand=True)
    for word in ranking[:30]:
        listing.insert(END, f'{word} — {counts[word]}')
    ttk.Button(frame, text='Закрити', command=window.destroy).pack(fill=X, pady=(10, 0))


def about_program():
    window = create_window('Про програму', '390x340')
    window.resizable(False, False)
    logo = Canvas(window, width=110, height=110, bg=PANEL, highlightthickness=0)
    logo.pack(pady=(15, 5))
    logo.create_rectangle(25, 8, 85, 102, fill=ACCENT, outline=ACCENT)
    for y in [30, 47, 64, 81]:
        logo.create_line(37, y, 73, y, fill=FG, width=4)
    ttk.Label(window, text='Блокнот', style='Title.TLabel').pack()
    ttk.Label(window, text='Текстовий редактор • Версія 1.0').pack(pady=5)
    ttk.Label(window, text='Розробник: Назарук Максим').pack(pady=4)
    ttk.Label(window, text='Дата розробки: 27.11.2026', style='Muted.TLabel').pack(pady=4)
    ttk.Button(window, text='Закрити', command=window.destroy).pack(pady=14)


menu_options = dict(tearoff=0, bg=PANEL, fg=FG, activebackground=ACCENT, activeforeground=BG, font=('Arial', 11))
main_menu = Menu(root, **menu_options)
file_menu = Menu(main_menu, **menu_options)
file_menu.add_command(label='Новий', command=new_file, accelerator='Ctrl+N')
file_menu.add_command(label='Відкрити...', command=open_file, accelerator='Ctrl+O')
file_menu.add_command(label='Зберегти', command=save_file, accelerator='Ctrl+S')
file_menu.add_command(label='Зберегти як...', command=save_as_file, accelerator='Ctrl+Shift+S')
file_menu.add_separator()
file_menu.add_command(label='Вихід', command=close_program)
main_menu.add_cascade(label='Файл', menu=file_menu)

edit_menu = Menu(main_menu, **menu_options)
for label, command, shortcut in [('Скасувати', undo_text, 'Ctrl+Z'), ('Повторити', redo_text, 'Ctrl+Y'), ('Вирізати', cut_text, 'Ctrl+X'), ('Копіювати', copy_text, 'Ctrl+C'), ('Вставити', paste_text, 'Ctrl+V'), ('Видалити виділене', delete_text, ''), ('Виділити все', select_all, 'Ctrl+A'), ('Пошук і заміна', find_replace, 'Ctrl+F')]:
    edit_menu.add_command(label=label, command=command, accelerator=shortcut)
edit_menu.add_separator()
edit_menu.add_command(label='Очистити документ', command=clear_text)
main_menu.add_cascade(label='Редагування', menu=edit_menu)

format_menu = Menu(main_menu, **menu_options)
format_menu.add_command(label='Шрифт і розмір...', command=select_font)
format_menu.add_command(label='Колір тексту...', command=select_color)
format_menu.add_checkbutton(label='Перенесення слів', variable=wrap_enabled, command=change_wrap)
main_menu.add_cascade(label='Формат', menu=format_menu)

tools_menu = Menu(main_menu, **menu_options)
tools_menu.add_command(label='Аналіз тексту', command=analyze_text)
main_menu.add_cascade(label='Інструменти', menu=tools_menu)
help_menu = Menu(main_menu, **menu_options)
help_menu.add_command(label='Про програму', command=about_program)
main_menu.add_cascade(label='Довідка', menu=help_menu)
root.config(menu=main_menu)

for label, command in [('Новий', new_file), ('Відкрити', open_file), ('Зберегти', save_file), ('Шрифт', select_font), ('Пошук', find_replace), ('Аналіз', analyze_text)]:
    ttk.Button(toolbar, text=label, command=command).pack(side=LEFT, padx=3)


def shortcut(function):
    def action(event):
        function()
        return 'break'
    return action


for key, function in [('n', new_file), ('o', open_file), ('s', save_file), ('Shift-S', save_as_file), ('f', find_replace)]:
    root.bind('<Control-' + key + '>', shortcut(function))
for key, function in [('a', select_all), ('c', copy_text), ('v', paste_text), ('x', cut_text), ('z', undo_text), ('y', redo_text)]:
    editor.bind('<Control-' + key + '>', shortcut(function))

editor.bind('<<Modified>>', modified)
root.protocol('WM_DELETE_WINDOW', close_program)
update_status()
editor.focus()
root.mainloop()

