import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os


class AppGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Локальный ИИ-помощник")
        self.root.geometry("900x700")
        self.root.minsize(700, 500)

        self.send_callback = None
        self.translate_callback = None
        self.photo_callback = None
        self.chef_callback = None
        self.tutor_callback = None
        self.therapist_callback = None
        self.psychologist_callback = None
        self.model = None

        self._create_menu()
        self._create_notebook()
        self._create_chat_tab()
        self._create_translate_tab()
        self._create_photo_tab()
        self._create_chef_tab()
        self._create_tutor_tab()
        self._create_therapist_tab()
        self._create_psychologist_tab()
        self._create_status_bar()

    def _create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

    def _create_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.chat_tab = ttk.Frame(self.notebook)
        self.translate_tab = ttk.Frame(self.notebook)
        self.photo_tab = ttk.Frame(self.notebook)
        self.chef_tab = ttk.Frame(self.notebook)
        self.tutor_tab = ttk.Frame(self.notebook)
        self.therapist_tab = ttk.Frame(self.notebook)
        self.psychologist_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.chat_tab, text="Чат")
        self.notebook.add(self.translate_tab, text="Перевод")
        self.notebook.add(self.photo_tab, text="Фото")
        self.notebook.add(self.chef_tab, text="Шеф")
        self.notebook.add(self.tutor_tab, text="Репетитор")
        self.notebook.add(self.therapist_tab, text="Терапевт")
        self.notebook.add(self.psychologist_tab, text="Психолог")

    # ==================== ЧАТ ====================
    def _create_chat_tab(self):
        input_frame = ttk.LabelFrame(self.chat_tab, text="Ввод", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        self.input_text = scrolledtext.ScrolledText(input_frame, height=4, wrap=tk.WORD, font=("Segoe UI", 11))
        self.input_text.pack(fill=tk.X)
        btn_frame = ttk.Frame(input_frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        self.send_button = ttk.Button(btn_frame, text="Отправить", command=self._on_send)
        self.send_button.pack(side=tk.LEFT, padx=5)
        self.clear_button = ttk.Button(btn_frame, text="Очистить", command=self._clear_chat)
        self.clear_button.pack(side=tk.RIGHT, padx=5)
        output_frame = ttk.LabelFrame(self.chat_tab, text="Диалог", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.output_text = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, state='disabled', font=("Segoe UI", 12))
        self.output_text.pack(fill=tk.BOTH, expand=True)
        self.root.bind("<Control-Return>", lambda e: self._on_send())

    # ==================== ПЕРЕВОД ====================
    def _create_translate_tab(self):
        lang_frame = ttk.Frame(self.translate_tab)
        lang_frame.pack(fill=tk.X, padx=10, pady=10)
        self.languages = ["Русский", "Английский", "Немецкий", "Французский", "Испанский", "Китайский"]
        ttk.Label(lang_frame, text="С:").pack(side=tk.LEFT, padx=5)
        self.src_lang = ttk.Combobox(lang_frame, values=self.languages, state="readonly", width=12)
        self.src_lang.set("Английский")
        self.src_lang.pack(side=tk.LEFT, padx=5)
        ttk.Label(lang_frame, text="на:").pack(side=tk.LEFT, padx=5)
        self.tgt_lang = ttk.Combobox(lang_frame, values=self.languages, state="readonly", width=12)
        self.tgt_lang.set("Русский")
        self.tgt_lang.pack(side=tk.LEFT, padx=5)
        self.btn_translate = ttk.Button(lang_frame, text="Перевести", command=self._on_translate)
        self.btn_translate.pack(side=tk.LEFT, padx=15)
        text_frame = ttk.Frame(self.translate_tab)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        left_frame = ttk.LabelFrame(text_frame, text="Исходный текст", padding=5)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        self.translate_input = scrolledtext.ScrolledText(left_frame, wrap=tk.WORD, font=("Segoe UI", 11))
        self.translate_input.pack(fill=tk.BOTH, expand=True)
        right_frame = ttk.LabelFrame(text_frame, text="Перевод", padding=5)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        self.translate_output = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD, state='disabled', font=("Segoe UI", 11))
        self.translate_output.pack(fill=tk.BOTH, expand=True)

    # ==================== ФОТО ====================
    def _create_photo_tab(self):
        control_frame = ttk.Frame(self.photo_tab)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        self.btn_load_photo = ttk.Button(control_frame, text="Загрузить фото", command=self._load_photo)
        self.btn_load_photo.pack(side=tk.LEFT, padx=5)
        self.btn_enhance = ttk.Button(control_frame, text="Оживить", command=self._on_enhance, state='disabled')
        self.btn_enhance.pack(side=tk.LEFT, padx=5)
        preview_frame = ttk.Frame(self.photo_tab)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        left = ttk.LabelFrame(preview_frame, text="Исходное фото", padding=5)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        self.lbl_original = ttk.Label(left, text="Фото не выбрано")
        self.lbl_original.pack(expand=True)
        right = ttk.LabelFrame(preview_frame, text="Результат", padding=5)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        self.lbl_result = ttk.Label(right, text="")
        self.lbl_result.pack(expand=True)
        self.btn_save_photo = ttk.Button(self.photo_tab, text="Сохранить результат", command=self._save_photo, state='disabled')
        self.btn_save_photo.pack(pady=10)
        self.photo_path = None
        self.result_path = None

    # ==================== ШЕФ ====================
    def _create_chef_tab(self):
        input_frame = ttk.Frame(self.chef_tab)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        self.chef_input = ttk.Entry(input_frame, font=("Segoe UI", 11))
        self.chef_input.pack(fill=tk.X, pady=5)
        self.chef_input.bind("<Return>", lambda e: self._on_chef_ask())
        self.btn_chef_ask = ttk.Button(input_frame, text="Спросить шефа", command=self._on_chef_ask)
        self.btn_chef_ask.pack(side=tk.LEFT, padx=5)
        self.chef_output = scrolledtext.ScrolledText(self.chef_tab, wrap=tk.WORD, font=("Segoe UI", 12))
        self.chef_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    # ==================== РЕПЕТИТОР ====================
    def _create_tutor_tab(self):
        settings_frame = ttk.Frame(self.tutor_tab)
        settings_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Label(settings_frame, text="Возраст:").pack(side=tk.LEFT, padx=5)
        self.tutor_age = ttk.Combobox(settings_frame, values=["младшая", "средняя", "старшая"], state="readonly", width=15)
        self.tutor_age.set("средняя")
        self.tutor_age.pack(side=tk.LEFT, padx=5)
        ttk.Label(settings_frame, text="Действие:").pack(side=tk.LEFT, padx=5)
        self.tutor_action = ttk.Combobox(settings_frame, values=["Объяснить тему", "Проверить решение", "План сочинения", "Задача для тренировки"], state="readonly", width=25)
        self.tutor_action.set("Объяснить тему")
        self.tutor_action.pack(side=tk.LEFT, padx=5)
        self.btn_tutor = ttk.Button(settings_frame, text="Спросить", command=self._on_tutor_ask)
        self.btn_tutor.pack(side=tk.LEFT, padx=10)
        self.tutor_input = scrolledtext.ScrolledText(self.tutor_tab, height=4, wrap=tk.WORD, font=("Segoe UI", 11))
        self.tutor_input.pack(fill=tk.X, padx=10, pady=5)
        self.tutor_output = scrolledtext.ScrolledText(self.tutor_tab, wrap=tk.WORD, font=("Segoe UI", 12), state='disabled')
        self.tutor_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    # ==================== ТЕРАПЕВТ ====================
    def _create_therapist_tab(self):
        warn = ttk.Label(self.therapist_tab, text="Агент не ставит диагноз. При серьёзных симптомах вызывайте скорую!", foreground="red", wraplength=700)
        warn.pack(fill=tk.X, padx=10, pady=5)
        ttk.Label(self.therapist_tab, text="Опишите жалобы:").pack(anchor="w", padx=10, pady=(10, 0))
        self.th_input = scrolledtext.ScrolledText(self.therapist_tab, height=4, wrap=tk.WORD, font=("Segoe UI", 11))
        self.th_input.pack(fill=tk.X, padx=10, pady=5)
        extra_frame = ttk.Frame(self.therapist_tab)
        extra_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Label(extra_frame, text="Возраст:").pack(side=tk.LEFT)
        self.th_age = ttk.Entry(extra_frame, width=5)
        self.th_age.pack(side=tk.LEFT, padx=5)
        ttk.Label(extra_frame, text="Температура:").pack(side=tk.LEFT)
        self.th_temp = ttk.Entry(extra_frame, width=5)
        self.th_temp.pack(side=tk.LEFT, padx=5)
        self.btn_th = ttk.Button(extra_frame, text="Анализировать", command=self._on_th_analyze)
        self.btn_th.pack(side=tk.LEFT, padx=10)
        self.th_output = scrolledtext.ScrolledText(self.therapist_tab, wrap=tk.WORD, font=("Segoe UI", 12), state='disabled')
        self.th_output.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    # ==================== ПСИХОЛОГ ====================
    def _create_psychologist_tab(self):
        warn = ttk.Label(self.psychologist_tab, text="Агент не заменяет психолога. Телефон доверия: 8-800-2000-122", foreground="blue", wraplength=700)
        warn.pack(fill=tk.X, padx=10, pady=5)
        self.psych_history = scrolledtext.ScrolledText(self.psychologist_tab, wrap=tk.WORD, font=("Segoe UI", 12), state='disabled', height=15)
        self.psych_history.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        input_frame = ttk.Frame(self.psychologist_tab)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        self.psych_input = ttk.Entry(input_frame, font=("Segoe UI", 12))
        self.psych_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.psych_input.bind("<Return>", lambda e: self._on_psych_send())
        self.btn_psych_send = ttk.Button(input_frame, text="Отправить", command=self._on_psych_send)
        self.btn_psych_send.pack(side=tk.RIGHT)
        self.btn_clear_psych = ttk.Button(self.psychologist_tab, text="Новая сессия", command=self._clear_psych)
        self.btn_clear_psych.pack(pady=5)
        self.psych_context = []

    # ==================== СТАТУС-БАР ====================
    def _create_status_bar(self):
        self.status_var = tk.StringVar(value="Готов")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W, padding=(5, 2))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ==================== ОБРАБОТЧИКИ ====================
    def _on_send(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text or not self.send_callback:
            return
        self.input_text.delete("1.0", tk.END)
        self.display_message(f"Вы: {text}\n")
        self.set_status("Думаю...")
        self.send_button.configure(state='disabled')
        threading.Thread(target=self._run_send, args=(text,), daemon=True).start()

    def _run_send(self, text):
        try:
            response = self.send_callback(text)
            self.root.after(0, lambda r=response: self._show_response(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _show_response(self, text):
        self.display_message(f"Ассистент: {text}\n")
        self.set_status("Готов")
        self.send_button.configure(state='normal')

    def _show_error(self, msg):
        self.display_message(f"Ошибка: {msg}\n")
        self.set_status("Ошибка")
        self.send_button.configure(state='normal')

    def _clear_chat(self):
        self.output_text.configure(state='normal')
        self.output_text.delete("1.0", tk.END)
        self.output_text.configure(state='disabled')

    def _on_translate(self):
        text = self.translate_input.get("1.0", tk.END).strip()
        if not text or not self.translate_callback:
            return
        src = self.src_lang.get()
        tgt = self.tgt_lang.get()
        self.set_status("Перевод...")
        self.btn_translate.configure(state='disabled')
        threading.Thread(target=self._run_translate, args=(text, src, tgt), daemon=True).start()

    def _run_translate(self, text, src, tgt):
        try:
            result = self.translate_callback(text, src, tgt)
            self.root.after(0, lambda r=result: self._show_translation(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _show_translation(self, text):
        self.translate_output.configure(state='normal')
        self.translate_output.delete("1.0", tk.END)
        self.translate_output.insert("1.0", text)
        self.translate_output.configure(state='disabled')
        self.set_status("Готов")
        self.btn_translate.configure(state='normal')

    def _load_photo(self):
        from PIL import Image, ImageTk
        path = filedialog.askopenfilename(title="Выберите фото", filetypes=[("Изображения", "*.jpg *.jpeg *.png *.bmp")])
        if path:
            self.photo_path = path
            img = Image.open(path)
            img.thumbnail((350, 350), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.lbl_original.configure(image=photo, text="")
            self.lbl_original.image = photo
            self.btn_enhance.configure(state='normal')

    def _on_enhance(self):
        if not self.photo_path or not self.photo_callback:
            return
        self.set_status("Обработка фото...")
        self.btn_enhance.configure(state='disabled')
        threading.Thread(target=self._run_enhance, daemon=True).start()

    def _run_enhance(self):
        try:
            result = self.photo_callback(self.photo_path)
            self.result_path = result
            self.root.after(0, lambda r=result: self._show_enhance_result(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _show_enhance_result(self, path):
        from PIL import Image, ImageTk
        img = Image.open(path)
        img.thumbnail((350, 350), Image.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        self.lbl_result.configure(image=photo, text="")
        self.lbl_result.image = photo
        self.btn_enhance.configure(state='normal')
        self.btn_save_photo.configure(state='normal')
        self.set_status("Готово")

    def _save_photo(self):
        if self.result_path:
            save_path = filedialog.asksaveasfilename(title="Сохранить результат", defaultextension=".jpg", filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")])
            if save_path:
                import shutil
                shutil.copy2(self.result_path, save_path)
                messagebox.showinfo("Сохранено", f"Результат сохранён в {save_path}")

    # --- Шеф ---
    def _on_chef_ask(self):
        query = self.chef_input.get().strip()
        if not query or not self.chef_callback:
            return
        self.chef_input.delete(0, tk.END)
        self.chef_output.insert(tk.END, f"Вы: {query}\n")
        self.set_status("Шеф думает...")
        self.btn_chef_ask.configure(state='disabled')
        threading.Thread(target=self._run_chef, args=(query,), daemon=True).start()

    def _run_chef(self, query):
        try:
            result = self.chef_callback(query)
            self.root.after(0, lambda r=result: self._chef_response(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _chef_response(self, text):
        self.chef_output.insert(tk.END, f"Шеф: {text}\n\n")
        self.chef_output.see(tk.END)
        self.set_status("Готов")
        self.btn_chef_ask.configure(state='normal')

    # --- Репетитор ---
    def _on_tutor_ask(self):
        query = self.tutor_input.get("1.0", tk.END).strip()
        if not query or not self.tutor_callback:
            return
        age = self.tutor_age.get()
        action = self.tutor_action.get()
        self.set_status("Репетитор думает...")
        self.btn_tutor.configure(state='disabled')
        threading.Thread(target=self._run_tutor, args=(query, age, action), daemon=True).start()

    def _run_tutor(self, query, age, action):
        try:
            result = self.tutor_callback(query, age, action)
            self.root.after(0, lambda r=result: self._tutor_response(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _tutor_response(self, text):
        self.tutor_output.configure(state='normal')
        self.tutor_output.insert(tk.END, text + "\n\n" + "="*50 + "\n\n")
        self.tutor_output.see(tk.END)
        self.tutor_output.configure(state='disabled')
        self.set_status("Готов")
        self.btn_tutor.configure(state='normal')

    # --- Терапевт ---
    def _on_th_analyze(self):
        query = self.th_input.get("1.0", tk.END).strip()
        if not query or not self.therapist_callback:
            return
        age = self.th_age.get().strip()
        temp = self.th_temp.get().strip()
        self.set_status("Терапевт думает...")
        self.btn_th.configure(state='disabled')
        threading.Thread(target=self._run_th, args=(query, age, temp), daemon=True).start()

    def _run_th(self, query, age, temp):
        try:
            result = self.therapist_callback(query, age, temp)
            self.root.after(0, lambda r=result: self._th_response(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _th_response(self, text):
        self.th_output.configure(state='normal')
        self.th_output.insert(tk.END, text + "\n\n")
        self.th_output.see(tk.END)
        self.th_output.configure(state='disabled')
        self.set_status("Готов")
        self.btn_th.configure(state='normal')

    # --- Психолог ---
    def _on_psych_send(self):
        msg = self.psych_input.get().strip()
        if not msg or not self.psychologist_callback:
            return
        self.psych_input.delete(0, tk.END)
        self.psych_history.configure(state='normal')
        self.psych_history.insert(tk.END, f"Вы: {msg}\n")
        self.psych_history.configure(state='disabled')
        self.set_status("Психолог думает...")
        self.btn_psych_send.configure(state='disabled')
        threading.Thread(target=self._run_psych, args=(msg,), daemon=True).start()

    def _run_psych(self, msg):
        try:
            context = "\n".join(self.psych_context[-10:])
            result = self.psychologist_callback(msg, context)
            self.psych_context.append(f"Вы: {msg}")
            self.psych_context.append(f"Психолог: {result}")
            self.root.after(0, lambda r=result: self._psych_response(r))
        except Exception as e:
            self.root.after(0, lambda: self._show_error(str(e)))

    def _psych_response(self, text):
        self.psych_history.configure(state='normal')
        self.psych_history.insert(tk.END, f"Психолог: {text}\n\n")
        self.psych_history.see(tk.END)
        self.psych_history.configure(state='disabled')
        self.set_status("Готов")
        self.btn_psych_send.configure(state='normal')

    def _clear_psych(self):
        self.psych_context = []
        self.psych_history.configure(state='normal')
        self.psych_history.delete("1.0", tk.END)
        self.psych_history.insert(tk.END, "Психолог: Здравствуйте. Я здесь, чтобы выслушать вас.\n\n")
        self.psych_history.configure(state='disabled')

    # ==================== ОБЩИЕ ====================
    def display_message(self, text):
        self.output_text.configure(state='normal')
        self.output_text.insert(tk.END, text + "\n")
        self.output_text.see(tk.END)
        self.output_text.configure(state='disabled')

    def set_status(self, text):
        self.status_var.set(text)
        self.root.update_idletasks()
