import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os
import re
import zipfile
import subprocess
import sys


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
        self.ocr_callback = None
        self.vision_analyze_callback = None
        self.vision_chat_callback = None
        self.model = None

        self.scripts_dir = os.path.dirname(os.path.abspath(__file__))

        self.book_folder = None
        self.downloaded_file = None
        self.current_pdf = None
        self.current_png_folder = None
        self.current_text_file = None

        self._create_menu()
        self._create_notebook()
        self._create_chat_tab()
        self._create_translate_tab()
        self._create_photo_tab()
        self._create_chef_tab()
        self._create_tutor_tab()
        self._create_therapist_tab()
        self._create_psychologist_tab()
        self._create_book_tab()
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
        self.book_tab = ttk.Frame(self.notebook)
        self.vision_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.chat_tab, text="Чат")
        self.notebook.add(self.translate_tab, text="Перевод")
        self.notebook.add(self.photo_tab, text="Фото")
        self.notebook.add(self.chef_tab, text="Шеф")
        self.notebook.add(self.tutor_tab, text="Репетитор")
        self.notebook.add(self.therapist_tab, text="Терапевт")
        self.notebook.add(self.psychologist_tab, text="Психолог")
        self.notebook.add(self.book_tab, text="Книги")
        self.notebook.add(self.vision_tab, text="Зрение")
        self._create_vision_tab()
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
         # ==================== ЗРЕНИЕ ====================
    def _create_vision_tab(self):
        """Создание вкладки для работы с изображениями через GLM-4.6V-Flash"""
        
        # Выбор режима
        mode_frame = ttk.LabelFrame(self.vision_tab, text="Режим работы", padding=10)
        mode_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        self.vision_mode = tk.StringVar(value="describe")
        
        modes = [
            ("📝 Описать изображение", "describe"),
            ("💬 Чат по изображению", "chat"),
            ("🔤 Извлечь текст (OCR)", "ocr"),
            ("🌐 Перевести текст с фото", "translate")
        ]
        
        for text, value in modes:
            ttk.Radiobutton(
                mode_frame, text=text, variable=self.vision_mode, value=value
            ).pack(side=tk.LEFT, padx=10)
        
        # Загрузка изображения
        load_frame = ttk.Frame(self.vision_tab)
        load_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.btn_load_image = ttk.Button(
            load_frame, text="📁 Загрузить изображение", 
            command=self._load_vision_image
        )
        self.btn_load_image.pack(side=tk.LEFT, padx=5)
        
        self.lbl_image_path = ttk.Label(
            load_frame, text="Изображение не выбрано", 
            foreground="gray"
        )
        self.lbl_image_path.pack(side=tk.LEFT, padx=10)
        
        self.btn_clear_vision = ttk.Button(
            load_frame, text="Очистить", 
            command=self._clear_vision
        )
        self.btn_clear_vision.pack(side=tk.RIGHT, padx=5)
        
        # Вопрос для чата (показывается только в режиме "Чат")
        self.vision_question_frame = ttk.LabelFrame(
            self.vision_tab, text="Вопрос к изображению", padding=5
        )
        self.vision_question_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.vision_question = ttk.Entry(
            self.vision_question_frame, font=("Segoe UI", 11)
        )
        self.vision_question.pack(fill=tk.X, pady=2)
        self.vision_question.insert(0, "Что изображено на этой картинке? Подробно опиши.")
        
        # Кнопка анализа
        self.btn_analyze_vision = ttk.Button(
            self.vision_tab, text="🔍 Анализировать", 
            command=self._on_vision_analyze, state='disabled'
        )
        self.btn_analyze_vision.pack(pady=10)
        
        # Результат с прогрессом
        result_frame = ttk.LabelFrame(self.vision_tab, text="Результат анализа", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Панель с изображением и текстом
        paned = ttk.PanedWindow(result_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)
        
        # Левая панель - превью изображения
        preview_frame = ttk.Frame(paned)
        preview_frame.configure(width=300)
        
        preview_label = ttk.Label(preview_frame, text="Предпросмотр", font=("Segoe UI", 10))
        preview_label.pack(pady=5)
        
        self.lbl_preview = ttk.Label(preview_frame, text="Изображение\nне загружено", 
                                     foreground="gray", font=("Segoe UI", 9))
        self.lbl_preview.pack(expand=True, padx=10, pady=10)
        
        paned.add(preview_frame, weight=1)
        
        # Правая панель - результат
        result_text_frame = ttk.Frame(paned)
        
        self.vision_result = scrolledtext.ScrolledText(
            result_text_frame, wrap=tk.WORD, font=("Segoe UI", 11),
            state='normal'
        )
        self.vision_result.pack(fill=tk.BOTH, expand=True)
        self.vision_result.insert("1.0", "Загрузите изображение и нажмите «Анализировать»")
        self.vision_result.configure(state='disabled')
        
        paned.add(result_text_frame, weight=2)
        
        # Информация о модели
        info_frame = ttk.Frame(self.vision_tab)
        info_frame.pack(fill=tk.X, padx=10, pady=(0, 5))
        ttk.Label(
            info_frame, 
            text="Модель: GLM-4.6V-Flash (Q8_0) | Поддерживает описание, OCR, чат по изображениям",
            foreground="gray", font=("Segoe UI", 8)
        ).pack(side=tk.LEFT)
        
        self.vision_image_path = None
    
    def _load_vision_image(self):
        """Загрузка изображения для анализа"""
        path = filedialog.askopenfilename(
            title="Выберите изображение для анализа",
            filetypes=[
                ("Все изображения", "*.jpg *.jpeg *.png *.bmp *.gif *.webp"),
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("BMP", "*.bmp"),
                ("GIF", "*.gif"),
                ("WebP", "*.webp")
            ]
        )
        if path:
            self.vision_image_path = path
            self.lbl_image_path.configure(
                text=os.path.basename(path), 
                foreground="green"
            )
            self.btn_analyze_vision.configure(state='normal')
            
            # Показываем превью
            try:
                from PIL import Image, ImageTk
                img = Image.open(path)
                img.thumbnail((280, 280), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.lbl_preview.configure(image=photo, text="")
                self.lbl_preview.image = photo
                
                # Информация о размере
                orig_size = os.path.getsize(path) / 1024
                self.set_status(f"Загружено: {os.path.basename(path)} ({orig_size:.0f} КБ)")
            except Exception as e:
                self.lbl_preview.configure(text=f"Ошибка загрузки:\n{e}", image="")
    
    def _clear_vision(self):
        """Очистка результатов"""
        self.vision_image_path = None
        self.lbl_image_path.configure(text="Изображение не выбрано", foreground="gray")
        self.lbl_preview.configure(image="", text="Изображение\nне загружено")
        self.btn_analyze_vision.configure(state='disabled')
        self.vision_result.configure(state='normal')
        self.vision_result.delete("1.0", tk.END)
        self.vision_result.insert("1.0", "Загрузите изображение и нажмите «Анализировать»")
        self.vision_result.configure(state='disabled')
        self.set_status("Готов")
    
    def _on_vision_analyze(self):
        """Запуск анализа изображения"""
        if not self.vision_image_path:
            messagebox.showwarning("Внимание", "Сначала загрузите изображение")
            return
        
        if not self.vision_chat_callback:
            messagebox.showerror("Ошибка", "Vision callback не установлен")
            return
        
        mode = self.vision_mode.get()
        mode_names = {
            "describe": "Описание",
            "chat": "Чат",
            "ocr": "OCR",
            "translate": "Перевод текста"
        }
        
        self.btn_analyze_vision.configure(state='disabled')
        self.btn_load_image.configure(state='disabled')
        self.set_status(f"Анализ: {mode_names.get(mode, mode)}...")
        
        self.vision_result.configure(state='normal')
        self.vision_result.delete("1.0", tk.END)
        self.vision_result.insert("1.0", f"🔍 Выполняю анализ ({mode_names.get(mode, mode)})...\n")
        self.vision_result.see(tk.END)
        self.vision_result.configure(state='disabled')
        
        threading.Thread(
            target=self._run_vision_analysis, 
            args=(mode,), 
            daemon=True
        ).start()
    
    def _run_vision_analysis(self, mode):
        """Выполнение анализа в отдельном потоке"""
        import base64
        
        # Читаем и кодируем изображение
        with open(self.vision_image_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        # Формируем промпт в зависимости от режима
        if mode == "describe":
            prompt = "Опиши подробно, что изображено на этой картинке. Опиши объекты, людей, текст, цвета, настроение. Отвечай на русском языке."
        elif mode == "chat":
            question = self.vision_question.get().strip()
            prompt = question if question else "Что изображено на этой картинке? Подробно опиши."
        elif mode == "ocr":
            prompt = "Извлеки весь текст с этого изображения. Верни только текст, без пояснений и форматирования."
        elif mode == "translate":
            prompt = "Извлеки весь текст с изображения и переведи его на русский язык. Сначала покажи оригинальный текст, затем перевод."
        else:
            prompt = "Опиши это изображение подробно на русском языке."
        
        try:
            result = self.vision_chat_callback(img_base64, prompt)
            self.root.after(0, lambda r=result: self._show_vision_result(r, mode))
        except Exception as e:
            self.root.after(0, lambda err=str(e): self._show_vision_error(err))
    
    def _show_vision_result(self, text, mode):
        """Показ результата анализа"""
        self.vision_result.configure(state='normal')
        self.vision_result.delete("1.0", tk.END)
        self.vision_result.insert("1.0", text)
        self.vision_result.see("1.0")
        self.vision_result.configure(state='disabled')
        
        self.btn_analyze_vision.configure(state='normal')
        self.btn_load_image.configure(state='normal')
        self.set_status("Готово")
    
    def _show_vision_error(self, error):
        """Показ ошибки"""
        self.vision_result.configure(state='normal')
        self.vision_result.delete("1.0", tk.END)
        self.vision_result.insert("1.0", f"❌ Ошибка анализа:\n\n{error}")
        self.vision_result.configure(state='disabled')
        
        self.btn_analyze_vision.configure(state='normal')
        self.btn_load_image.configure(state='normal')
        self.set_status("Ошибка анализа")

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

    # ==================== КНИГИ ====================
    def _create_book_tab(self):
        search_frame = ttk.LabelFrame(self.book_tab, text="Поиск и скачивание книги", padding=10)
        search_frame.pack(fill=tk.X, padx=10, pady=(10, 5))

        mode_frame = ttk.Frame(search_frame)
        mode_frame.pack(fill=tk.X, pady=2)
        self.search_mode = tk.StringVar(value="url")
        ttk.Radiobutton(mode_frame, text="Прямая ссылка (PDF/ZIP/HTML)", variable=self.search_mode, value="url").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(mode_frame, text="Поиск по названию", variable=self.search_mode, value="search").pack(side=tk.LEFT, padx=5)

        ttk.Label(search_frame, text="Название книги или URL:").pack(anchor="w")
        search_row = ttk.Frame(search_frame)
        search_row.pack(fill=tk.X, pady=5)
        self.book_search = ttk.Entry(search_row, font=("Segoe UI", 11))
        self.book_search.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.book_search.bind("<Return>", lambda e: self._on_search_book())
        self.btn_book_search = ttk.Button(search_row, text="🔍 Скачать", command=self._on_search_book)
        self.btn_book_search.pack(side=tk.LEFT, padx=2)
        self.btn_local_file = ttk.Button(search_row, text="📂 Локальный", command=self._on_select_local_file)
        self.btn_local_file.pack(side=tk.LEFT, padx=2)

        pipeline_frame = ttk.LabelFrame(self.book_tab, text="Конвейер обработки", padding=10)
        pipeline_frame.pack(fill=tk.X, padx=10, pady=5)

        btn_row1 = ttk.Frame(pipeline_frame)
        btn_row1.pack(fill=tk.X, pady=2)
        self.btn_pdf_to_png = ttk.Button(btn_row1, text="1. PDF → PNG", command=self._on_pdf_to_png, state='disabled')
        self.btn_pdf_to_png.pack(side=tk.LEFT, padx=2)
        self.btn_ocr = ttk.Button(btn_row1, text="2. Распознать текст (OCR)", command=self._on_ocr, state='disabled')
        self.btn_ocr.pack(side=tk.LEFT, padx=2)
        self.btn_merge = ttk.Button(btn_row1, text="3. Объединить", command=self._on_merge, state='disabled')
        self.btn_merge.pack(side=tk.LEFT, padx=2)
        self.btn_translate_book = ttk.Button(btn_row1, text="4. Перевести", command=self._on_translate_book, state='disabled')
        self.btn_translate_book.pack(side=tk.LEFT, padx=2)

        btn_row2 = ttk.Frame(pipeline_frame)
        btn_row2.pack(fill=tk.X, pady=2)
        self.btn_run_all = ttk.Button(btn_row2, text="▶ Запустить всё", command=self._on_run_all, state='disabled')
        self.btn_run_all.pack(side=tk.LEFT, padx=2)
        self.btn_open_result = ttk.Button(btn_row2, text="📂 Открыть результат", command=self._on_open_result, state='disabled')
        self.btn_open_result.pack(side=tk.LEFT, padx=2)

        log_frame = ttk.LabelFrame(self.book_tab, text="Лог выполнения", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.book_log = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.book_log.pack(fill=tk.BOTH, expand=True)

        self.book_progress = ttk.Progressbar(self.book_tab, mode='indeterminate')

    def _book_log_message(self, msg):
        self.book_log.configure(state='normal')
        self.book_log.insert(tk.END, msg + "\n")
        self.book_log.see(tk.END)
        self.book_log.configure(state='disabled')
        self.root.update_idletasks()

    def _on_select_local_file(self):
        file_path = filedialog.askopenfilename(
            title="Выберите файл книги",
            filetypes=[
                ("Все поддерживаемые", "*.pdf;*.zip;*.html;*.htm;*.txt"),
                ("PDF файлы", "*.pdf"),
                ("ZIP архивы", "*.zip"),
                ("Текстовые файлы", "*.txt;*.html;*.htm")
            ]
        )
        if file_path:
            self._book_log_message(f"\n{'='*60}")
            self._book_log_message(f"📂 Выбран локальный файл: {os.path.basename(file_path)}")
            self.book_search.delete(0, tk.END)
            self.book_search.insert(0, file_path)
            self._process_downloaded_file(file_path)

    def _on_search_book(self):
        query = self.book_search.get().strip()
        if not query:
            messagebox.showwarning("Внимание", "Введите название книги или URL")
            return

        if os.path.exists(query):
            self._book_log_message(f"\n{'='*60}")
            self._book_log_message(f"📂 Локальный файл: {query}")
            self._process_downloaded_file(query)
            return

        mode = self.search_mode.get()
        self.set_status(f"{'Скачивание' if mode == 'url' else 'Поиск'}: {query[:50]}...")
        self.btn_book_search.configure(state='disabled')
        self.book_progress.pack(fill=tk.X, padx=10, pady=2)
        self.book_progress.start()
        self._book_log_message(f"\n{'='*60}")
        self._book_log_message(f"{'📥 Прямая ссылка' if mode == 'url' else '🔍 Поиск'}: {query}")
        threading.Thread(target=self._run_search_book, args=(query,), daemon=True).start()

    def _run_search_book(self, query):
        try:
            mode = self.search_mode.get()

            if mode == "url":
                import requests
                safe_name = query.split('/')[-1] if '/' in query else 'book.ext'
                if '?' in safe_name:
                    safe_name = safe_name.split('?')[0]
                if not safe_name or '.' not in safe_name:
                    safe_name = 'downloaded_file.pdf'
                
                output_path = os.path.join(os.getcwd(), safe_name)
                
                self.root.after(0, lambda: self._book_log_message(f"📥 Скачивание: {safe_name}"))
                
                headers = {'User-Agent': 'Mozilla/5.0'}
                response = requests.get(query, headers=headers, stream=True, timeout=120)
                response.raise_for_status()
                
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            self.root.after(0, lambda p=progress: self.set_status(f"Скачивание: {p:.1f}%"))
                
                self.root.after(0, lambda: self._book_log_message(f"✅ Скачано: {safe_name}"))
                self._process_downloaded_file(output_path)
            else:
                try:
                    from search_and_download import search_and_download
                    result = search_and_download(query, output_folder=os.getcwd())
                    if result:
                        self.root.after(0, lambda r=result: self._process_downloaded_file(r))
                    else:
                        self.root.after(0, lambda: self._on_search_complete(None))
                except ImportError:
                    self.root.after(0, lambda: self._book_log_message("❌ Модуль search_and_download не найден"))
                    self.root.after(0, lambda: self._on_search_complete(None))
        except Exception as e:
            self.root.after(0, lambda: self._on_search_error(str(e)))

    def _process_downloaded_file(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        self.root.after(0, lambda: self._book_log_message(f"📄 Получен файл: {os.path.basename(file_path)} ({ext})"))

        if ext == '.pdf':
            self.current_pdf = file_path
            self.downloaded_file = file_path
            self.root.after(0, lambda: self._book_log_message(f"✅ PDF готов к обработке"))
            self.root.after(0, lambda p=file_path: self._on_search_complete(p))

        elif ext == '.zip':
            self.root.after(0, lambda: self._book_log_message("📦 Распаковка ZIP архива..."))
            extract_folder = file_path.replace('.zip', '')
            os.makedirs(extract_folder, exist_ok=True)

            try:
                with zipfile.ZipFile(file_path, 'r') as zf:
                    zf.extractall(extract_folder)
                self.root.after(0, lambda: self._book_log_message(f"✅ Распаковано в: {extract_folder}"))

                pdf_files = []
                for root_dir, dirs, files in os.walk(extract_folder):
                    for f in files:
                        if f.lower().endswith('.pdf'):
                            pdf_files.append(os.path.join(root_dir, f))

                if pdf_files:
                    pdf_path = pdf_files[0]
                    self.current_pdf = pdf_path
                    self.downloaded_file = pdf_path
                    self.root.after(0, lambda: self._book_log_message(f"📄 Найден PDF: {os.path.basename(pdf_path)}"))
                    self.root.after(0, lambda p=pdf_path: self._on_search_complete(p))
                else:
                    text_files = []
                    for root_dir, dirs, files in os.walk(extract_folder):
                        for f in files:
                            if f.lower().endswith(('.html', '.htm', '.txt')):
                                text_files.append(os.path.join(root_dir, f))
                    
                    if text_files:
                        self.current_text_file = text_files[0]
                        self.downloaded_file = text_files[0]
                        self.root.after(0, lambda: self._book_log_message(f"📄 Найден текст: {os.path.basename(text_files[0])}"))
                        self.root.after(0, lambda p=text_files[0]: self._on_search_complete(p))
                    else:
                        self.root.after(0, lambda: self._book_log_message("⚠️ PDF не найден в архиве"))
                        self.root.after(0, lambda: self._on_search_complete(None))

            except zipfile.BadZipFile:
                self.root.after(0, lambda: self._book_log_message("❌ Файл повреждён или не является ZIP"))
                self.root.after(0, lambda: self._on_search_complete(None))

        elif ext in ['.html', '.htm', '.txt']:
            self.current_text_file = file_path
            self.downloaded_file = file_path
            self.root.after(0, lambda: self._book_log_message(f"✅ Текстовый файл готов"))
            self.root.after(0, lambda p=file_path: self._on_search_complete(p))

        else:
            self.root.after(0, lambda: self._book_log_message(f"⚠️ Неизвестный формат: {ext}"))
            self.root.after(0, lambda p=file_path: self._on_search_complete(p))

    def _on_search_complete(self, file_path):
        self.book_progress.stop()
        self.book_progress.pack_forget()
        self.btn_book_search.configure(state='normal')

        if file_path and os.path.exists(file_path):
            self.book_folder = os.path.dirname(file_path)
            self.set_status(f"Файл готов: {os.path.basename(file_path)}")

            ext = os.path.splitext(file_path)[1].lower()
            if ext == '.pdf':
                self.btn_pdf_to_png.configure(state='normal')
                self.btn_ocr.configure(state='disabled')
            else:
                self.btn_pdf_to_png.configure(state='disabled')
                self.btn_ocr.configure(state='disabled')
            
            self.btn_merge.configure(state='normal')
            self.btn_translate_book.configure(state='normal')
            self.btn_run_all.configure(state='normal')
        else:
            self._book_log_message("❌ Не удалось получить файл")
            self.set_status("Ошибка загрузки")

    def _on_search_error(self, error):
        self.book_progress.stop()
        self.book_progress.pack_forget()
        self.btn_book_search.configure(state='normal')
        self._book_log_message(f"❌ Ошибка: {error}")
        self.set_status("Ошибка")

    def _on_pdf_to_png(self):
        if not self.current_pdf:
            self._book_log_message("❌ Нет PDF файла")
            return
        
        self.btn_pdf_to_png.configure(state='disabled')
        self._book_log_message("\n▶ Шаг 1: Конвертация PDF в PNG...")
        self.set_status("PDF → PNG...")
        
        threading.Thread(target=self._run_pdf_to_png, daemon=True).start()

    def _run_pdf_to_png(self):
        try:
            from pdf2image import convert_from_path
            
            POPPLER_PATH = r"C:\poppler\bin"
            pdf_name = os.path.splitext(os.path.basename(self.current_pdf))[0]
            output_folder = os.path.join(os.path.dirname(self.current_pdf), pdf_name)
            os.makedirs(output_folder, exist_ok=True)
            
            self.root.after(0, lambda: self._book_log_message(f"📄 Конвертация: {os.path.basename(self.current_pdf)}"))
            
            images = convert_from_path(self.current_pdf, dpi=200, poppler_path=POPPLER_PATH)
            
            for i, image in enumerate(images):
                page_num = i + 1
                image_name = f"{pdf_name}_page_{page_num:03d}.png"
                image_path = os.path.join(output_folder, image_name)
                image.save(image_path, "PNG")
            
            self.current_png_folder = output_folder
            self.root.after(0, lambda: self._book_log_message(f"✅ Готово! {len(images)} страниц сохранено в {output_folder}"))
            self.root.after(0, lambda: self.btn_ocr.configure(state='normal'))
            self.root.after(0, lambda: self.set_status("PDF → PNG готово"))
        
        except Exception as e:
            self.root.after(0, lambda: self._book_log_message(f"❌ Ошибка PDF→PNG: {e}"))
            self.root.after(0, lambda: self.set_status("Ошибка PDF→PNG"))

    def _on_ocr(self):
        if not self.current_png_folder:
            self._book_log_message("❌ Нет папки с PNG")
            return
        
        self.btn_ocr.configure(state='disabled')
        self._book_log_message("\n▶ Шаг 2: Распознавание текста (OCR)...")
        self.set_status("OCR...")
        
        threading.Thread(target=self._run_ocr, daemon=True).start()

    def _run_ocr(self):
        try:
            import glob
            
            png_files = sorted(glob.glob(os.path.join(self.current_png_folder, "*.png")))
            
            if not png_files:
                self.root.after(0, lambda: self._book_log_message("❌ Нет PNG файлов"))
                return
            
            self.root.after(0, lambda: self._book_log_message(f"🔍 Распознавание {len(png_files)} страниц..."))
            
            all_texts = []
            
            for i, png_path in enumerate(png_files, 1):
                page_name = os.path.basename(png_path)
                self.root.after(0, lambda n=page_name, idx=i: self._book_log_message(f"  [{idx}/{len(png_files)}] {n}..."))
                
                if self.ocr_callback:
                    text = self.ocr_callback(png_path)
                else:
                    text = f"[OCR callback не установлен]"
                
                all_texts.append(f"\n{'='*50}\nСтраница {i:03d}\n{'='*50}\n\n{text}")
                
                txt_path = png_path.replace('.png', '.txt')
                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.write(text)
            
            full_text_path = os.path.join(self.current_png_folder, f"{os.path.basename(self.current_png_folder)}_full_text.txt")
            with open(full_text_path, 'w', encoding='utf-8') as f:
                f.write(f"OCR результат\nМодель: GLM-4.6V-Flash\nСтраниц: {len(png_files)}\n")
                f.write("=" * 50 + "\n")
                f.write("\n".join(all_texts))
            
            self.current_text_file = full_text_path
            
            self.root.after(0, lambda: self._book_log_message(f"✅ OCR готов! Текст сохранён: {full_text_path}"))
            self.root.after(0, lambda: self.set_status("OCR готово"))
        
        except Exception as e:
            self.root.after(0, lambda: self._book_log_message(f"❌ Ошибка OCR: {e}"))
            self.root.after(0, lambda: self.set_status("Ошибка OCR"))

    def _on_merge(self):
        self.btn_merge.configure(state='disabled')
        self._book_log_message("\n▶ Шаг 3: Объединение текстов...")
        self.set_status("Объединение...")
        
        threading.Thread(target=self._run_merge, daemon=True).start()

    def _run_merge(self):
        try:
            import glob
            
            current_dir = os.getcwd()
            
            if self.current_text_file and os.path.exists(self.current_text_file):
                files_to_merge = [self.current_text_file]
            else:
                files_to_merge = glob.glob(os.path.join(current_dir, "*", "*_full_text.txt"))
            
            if not files_to_merge:
                files_to_merge = glob.glob(os.path.join(current_dir, "*.txt"))
                files_to_merge = [f for f in files_to_merge if not f.endswith('_russian.txt') and 'ALL_' not in f]
            
            if not files_to_merge:
                self.root.after(0, lambda: self._book_log_message("❌ Нет текстовых файлов для объединения"))
                return
            
            output_file = os.path.join(current_dir, "merged_all_texts.txt")
            
            with open(output_file, 'w', encoding='utf-8') as out:
                out.write("=" * 80 + "\n")
                out.write(f"ОБЪЕДИНЕННЫЙ ТЕКСТ ({len(files_to_merge)} файлов)\n")
                out.write("=" * 80 + "\n\n")
                
                for f in files_to_merge:
                    with open(f, 'r', encoding='utf-8', errors='ignore') as inf:
                        out.write(f"\n{'='*80}\nФайл: {os.path.basename(f)}\n{'='*80}\n\n")
                        out.write(inf.read())
                        out.write("\n\n")
            
            self.current_text_file = output_file
            self.root.after(0, lambda: self._book_log_message(f"✅ Объединено: {output_file}"))
            self.root.after(0, lambda: self.set_status("Объединение готово"))
        
        except Exception as e:
            self.root.after(0, lambda: self._book_log_message(f"❌ Ошибка объединения: {e}"))
            self.root.after(0, lambda: self.set_status("Ошибка объединения"))

    def _on_translate_book(self):
        if not self.current_text_file:
            self._book_log_message("❌ Нет текстового файла для перевода")
            return
        
        self.btn_translate_book.configure(state='disabled')
        self._book_log_message("\n▶ Шаг 4: Перевод на русский (HY-MT1.5-7B Q5)...")
        self.set_status("Перевод...")
        
        threading.Thread(target=self._run_translation, daemon=True).start()

    def _run_translation(self):
        try:
            with open(self.current_text_file, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            
            if len(text) < 50:
                self.root.after(0, lambda: self._book_log_message("⚠️ Текст слишком короткий"))
                return
            
            chunks = self._split_text_chunks(text, 4000)
            total = len(chunks)
            self.root.after(0, lambda: self._book_log_message(f"📝 Чанков для перевода: {total} (по ~4000 символов)"))
            
            translated = []
            for i, chunk in enumerate(chunks, 1):
                self.root.after(0, lambda idx=i, t=total: self._book_log_message(f"  [{idx}/{t}] Перевод..."))
                
                if self.translate_callback:
                    result = self.translate_callback(chunk, "Немецкий", "Русский")
                else:
                    result = chunk
                
                translated.append(result)
                
                progress = (i / total) * 100
                self.root.after(0, lambda p=progress: self.set_status(f"Перевод: {p:.1f}%"))
            
            output_path = self.current_text_file.replace('.txt', '_russian.txt')
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"Перевод\nМодель: HY-MT1.5-7B Q5_K_M\nЧанков: {total}\n")
                f.write("=" * 60 + "\n\n")
                f.write("\n\n".join(translated))
            
            self.current_text_file = output_path
            self.root.after(0, lambda: self._book_log_message(f"✅ Перевод готов: {output_path}"))
            self.root.after(0, lambda: self._book_log_message(f"📊 Переведено чанков: {total}"))
            self.root.after(0, lambda: self.btn_open_result.configure(state='normal'))
            self.root.after(0, lambda: self.set_status("Перевод готов"))
        
        except Exception as e:
            self.root.after(0, lambda: self._book_log_message(f"❌ Ошибка перевода: {e}"))
            self.root.after(0, lambda: self.set_status("Ошибка перевода"))

    def _split_text_chunks(self, text, size=4000):
        paragraphs = text.split('\n')
        chunks = []
        current = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            if len(para) > size:
                sentences = re.split(r'(?<=[.!?])\s+', para)
                for sent in sentences:
                    if len(current) + len(sent) + 1 <= size:
                        current = (current + " " + sent).strip() if current else sent
                    else:
                        if current:
                            chunks.append(current)
                        current = sent
            else:
                if len(current) + len(para) + 1 <= size:
                    current = (current + " " + para).strip() if current else para
                else:
                    if current:
                        chunks.append(current)
                    current = para
        
        if current:
            chunks.append(current)
        
        return chunks

    def _on_run_all(self):
        self.btn_run_all.configure(state='disabled')
        self.btn_book_search.configure(state='disabled')
        self.btn_pdf_to_png.configure(state='disabled')
        self.btn_ocr.configure(state='disabled')
        self.btn_merge.configure(state='disabled')
        self.btn_translate_book.configure(state='disabled')
        self.set_status("Запуск полного конвейера...")
        self._book_log_message("\n" + "="*60)
        self._book_log_message("🚀 ЗАПУСК ПОЛНОГО КОНВЕЙЕРА")
        self._book_log_message("="*60)
        threading.Thread(target=self._run_all_pipeline, daemon=True).start()

    def _run_all_pipeline(self):
        steps = [
            (self._run_pdf_to_png, "PDF → PNG"),
            (self._run_ocr, "OCR"),
            (self._run_merge, "Объединение"),
            (self._run_translation, "Перевод"),
        ]
        
        for step_func, step_name in steps:
            self.root.after(0, lambda n=step_name: self._book_log_message(f"\n▶ Шаг: {n}"))
            try:
                step_func()
            except Exception as e:
                self.root.after(0, lambda n=step_name, err=str(e): self._book_log_message(f"❌ {n} — {err}"))
                self.root.after(0, lambda: self._on_pipeline_done(False))
                return
        
        self.root.after(0, lambda: self._on_pipeline_done(True))

    def _on_pipeline_done(self, success):
        if success:
            self._book_log_message("\n" + "="*60)
            self._book_log_message("✅ КОНВЕЙЕР УСПЕШНО ЗАВЕРШЁН!")
            self._book_log_message("📂 Результат в папке проекта")
            self._book_log_message("="*60)
            self.set_status("Готово! Конвейер завершён успешно")
            self.btn_open_result.configure(state='normal')
        else:
            self._book_log_message("\n❌ Конвейер прерван из-за ошибки")
            self.set_status("Ошибка в конвейере")
        
        self.btn_run_all.configure(state='normal')
        self.btn_book_search.configure(state='normal')

    def _on_open_result(self):
        folder = os.getcwd()
        if sys.platform == 'win32':
            os.startfile(folder)
        elif sys.platform == 'darwin':
            subprocess.run(['open', folder])
        else:
            subprocess.run(['xdg-open', folder])
        self._book_log_message(f"📂 Открыта папка: {folder}")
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

