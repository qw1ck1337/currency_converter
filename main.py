import tkinter as tk
from tkinter import ttk, messagebox
from converter import CurrencyConverter

class CurrencyApp:
    """Графическое приложение для конвертации валют"""

    def __init__(self, root):
        self.root = root
        self.root.title("Конвертер валют")
        self.root.geometry("500x450")
        self.root.resizable(False, False)

        # Инициализация логики
        self.converter = CurrencyConverter()

        # Создание интерфейса
        self.create_widgets()
        self.update_currency_list()

    def create_widgets(self):
        # --- Блок конвертации ---
        conv_frame = tk.LabelFrame(self.root, text="Конвертация", padx=10, pady=10)
        conv_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(conv_frame, text="Сумма в рублях:").grid(row=0, column=0, sticky="w", pady=5)
        self.amount_entry = tk.Entry(conv_frame, width=20)
        self.amount_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(conv_frame, text="Валюта:").grid(row=1, column=0, sticky="w", pady=5)
        self.currency_var = tk.StringVar()
        self.currency_combo = ttk.Combobox(conv_frame, textvariable=self.currency_var, state="readonly", width=17)
        self.currency_combo.grid(row=1, column=1, padx=10, pady=5)

        self.convert_btn = tk.Button(conv_frame, text="Конвертировать", command=self.convert, bg="#4CAF50", fg="white")
        self.convert_btn.grid(row=2, column=0, columnspan=2, pady=10)

        self.result_label = tk.Label(conv_frame, text="", font=("Arial", 12, "bold"), fg="blue")
        self.result_label.grid(row=3, column=0, columnspan=2, pady=5)

        # --- Блок управления курсами (добавление/редактирование) ---
        admin_frame = tk.LabelFrame(self.root, text="Управление курсами (админ)", padx=10, pady=10)
        admin_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(admin_frame, text="Код валюты (USD, EUR...):").grid(row=0, column=0, sticky="w", pady=2)
        self.new_code_entry = tk.Entry(admin_frame, width=10)
        self.new_code_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(admin_frame, text="Курс (1 RUB = X):").grid(row=1, column=0, sticky="w", pady=2)
        self.new_rate_entry = tk.Entry(admin_frame, width=10)
        self.new_rate_entry.grid(row=1, column=1, padx=5, pady=2)

        btn_frame = tk.Frame(admin_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=5)

        self.add_btn = tk.Button(btn_frame, text="Добавить валюту", command=self.add_currency, bg="#2196F3", fg="white")
        self.add_btn.pack(side="left", padx=5)

        self.update_btn = tk.Button(btn_frame, text="Обновить курс", command=self.update_rate, bg="#FF9800", fg="white")
        self.update_btn.pack(side="left", padx=5)

        # --- Список текущих курсов ---
        list_frame = tk.LabelFrame(self.root, text="Текущие курсы (1 RUB →)")
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.rates_text = tk.Text(list_frame, height=8, width=40)
        self.rates_text.pack(side="left", fill="both", expand=True, padx=5, pady=5)

        scrollbar = tk.Scrollbar(list_frame, command=self.rates_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.rates_text.config(yscrollcommand=scrollbar.set)

        self.refresh_rates_display()

    def update_currency_list(self):
        """Обновляет выпадающий список валют"""
        currencies = self.converter.get_currencies()
        self.currency_combo['values'] = currencies
        if currencies:
            self.currency_var.set(currencies[0])

    def refresh_rates_display(self):
        """Отображает все текущие курсы в текстовом поле"""
        self.rates_text.delete(1.0, tk.END)
        for code, rate in self.converter.rates.items():
            self.rates_text.insert(tk.END, f"{code}: {rate:.6f}\n")

    def convert(self):
        """Обработчик конвертации с валидацией"""
        amount_str = self.amount_entry.get().strip()

        if not amount_str:
            messagebox.showerror("Ошибка", "Введите сумму в рублях.")
            return

        try:
            rubles = float(amount_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный ввод. Введите число.")
            return

        if rubles < 0:
            messagebox.showerror("Ошибка", "Сумма не может быть отрицательной.")
            return

        selected_currency = self.currency_var.get()
        if not selected_currency:
            messagebox.showerror("Ошибка", "Выберите валюту.")
            return

        result = self.converter.convert(rubles, selected_currency)
        if result is None:
            messagebox.showerror("Ошибка", "Не удалось выполнить конвертацию.")
            return

        # Форматирование результата
        if result.is_integer():
            result_str = f"{int(result)}"
        else:
            result_str = f"{result:.2f}"

        self.result_label.config(text=f"{result_str} {selected_currency}")

    def add_currency(self):
        """Добавляет новую валюту через JSON"""
        code = self.new_code_entry.get().strip().upper()
        rate_str = self.new_rate_entry.get().strip()

        if not code or not rate_str:
            messagebox.showerror("Ошибка", "Заполните оба поля.")
            return

        try:
            rate = float(rate_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Курс должен быть числом.")
            return

        if rate <= 0:
            messagebox.showerror("Ошибка", "Курс должен быть положительным.")
            return

        success = self.converter.add_currency(code, rate)
        if success:
            messagebox.showinfo("Успех", f"Валюта {code} добавлена.")
            self.update_currency_list()
            self.refresh_rates_display()
            self.new_code_entry.delete(0, tk.END)
            self.new_rate_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", "Валюта уже существует или неверные данные.")

    def update_rate(self):
        """Обновляет курс существующей валюты"""
        code = self.new_code_entry.get().strip().upper()
        rate_str = self.new_rate_entry.get().strip()

        if not code or not rate_str:
            messagebox.showerror("Ошибка", "Заполните оба поля.")
            return

        try:
            rate = float(rate_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Курс должен быть числом.")
            return

        if rate <= 0:
            messagebox.showerror("Ошибка", "Курс должен быть положительным.")
            return

        success = self.converter.update_rate(code, rate)
        if success:
            messagebox.showinfo("Успех", f"Курс {code} обновлён.")
            self.refresh_rates_display()
            self.new_code_entry.delete(0, tk.END)
            self.new_rate_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", f"Валюта {code} не найдена.")


if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyApp(root)
    root.mainloop()