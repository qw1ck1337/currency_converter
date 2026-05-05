import json
import os

class CurrencyConverter:
    """Класс для конвертации валют и работы с JSON"""

    def __init__(self, json_file="currencies.json"):
        self.json_file = json_file
        self.rates = self.load_rates()

    def load_rates(self):
        """Загружает курсы валют из JSON-файла"""
        if not os.path.exists(self.json_file):
            # Если файла нет, создаём с курсами по умолчанию
            default_rates = {
                "USD": 0.0108,
                "EUR": 0.0099,
                "GBP": 0.0085,
                "JPY": 1.62,
                "CNY": 0.078
            }
            self.save_rates(default_rates)
            return default_rates

        try:
            with open(self.json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data
        except (json.JSONDecodeError, IOError):
            # В случае ошибки возвращаем стандартные курсы
            return {"USD": 0.0108, "EUR": 0.0099, "GBP": 0.0085}

    def save_rates(self, rates=None):
        """Сохраняет курсы валют в JSON-файл"""
        if rates is None:
            rates = self.rates
        try:
            with open(self.json_file, "w", encoding="utf-8") as f:
                json.dump(rates, f, indent=4, ensure_ascii=False)
            self.rates = rates
            return True
        except IOError:
            return False

    def convert(self, rubles, currency):
        """
        Конвертирует рубли в выбранную валюту
        Возвращает float или None при ошибке
        """
        if not isinstance(rubles, (int, float)) or rubles < 0:
            return None
        if currency not in self.rates:
            return None
        return rubles * self.rates[currency]

    def get_currencies(self):
        """Возвращает список доступных валют"""
        return list(self.rates.keys())

    def add_currency(self, code, rate):
        """Добавляет новую валюту с проверкой"""
        if not code or not isinstance(code, str):
            return False
        if not isinstance(rate, (int, float)) or rate <= 0:
            return False
        if code in self.rates:
            return False
        self.rates[code.upper()] = rate
        return self.save_rates()

    def update_rate(self, code, new_rate):
        """Обновляет курс существующей валюты"""
        if code not in self.rates:
            return False
        if not isinstance(new_rate, (int, float)) or new_rate <= 0:
            return False
        self.rates[code] = new_rate
        return self.save_rates()