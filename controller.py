from model import ModelError

TABLES = {
    "1": {
        "name": "clients",
        "title": "Клієнти",
        "headers": ["Код", "ПІБ", "Телефон", "Email"],
        "key": ["Код клієнта"],
        "fields": ["ПІБ", "Телефон (+380XXXXXXXXX)", "Email (необов'язково)"],
    },
    "2": {
        "name": "accounts",
        "title": "Рахунки",
        "headers": ["Код", "IBAN", "Валюта", "Дата відкриття"],
        "key": ["Код рахунку"],
        "fields": ["IBAN (UA і 27 цифр)", "Валюта (UAH, USD, EUR)", "Дата відкриття (РРРР-ММ-ДД)"],
    },
    "3": {
        "name": "client_accounts",
        "title": "Користувачі рахунків",
        "headers": ["Код клієнта", "Код рахунку", "Роль"],
        "key": ["Код клієнта", "Код рахунку"],
        "fields": ["Роль (власник, довірена особа)"],
    },
    "4": {
        "name": "operations",
        "title": "Операції",
        "headers": ["Код", "Код рахунку", "Тип", "Сума", "Дата й час"],
        "key": ["Код операції"],
        "fields": [
            "Код рахунку",
            "Тип (поповнення, списання)",
            "Сума (більша за 0)",
            "Дата й час (РРРР-ММ-ДД ГГ:ХХ)",
        ],
    },
}

SEARCHES = {
    "1": {
        "name": "clients",
        "title": "Рахунки клієнтів",
        "headers": ["ПІБ", "Телефон", "IBAN", "Валюта", "Відкрито"],
        "filters": [
            "ПІБ, шаблон LIKE (наприклад, Мельник%)",
            "Має email (True, False)",
            "Рахунок відкрито від (РРРР-ММ-ДД)",
            "Рахунок відкрито до (РРРР-ММ-ДД)",
        ],
    },
    "2": {
        "name": "operations",
        "title": "Операції за сумою та датою",
        "headers": ["Код", "IBAN", "Валюта", "Тип", "Сума", "Дата й час"],
        "filters": [
            "Тип операції, шаблон LIKE (наприклад, спис%)",
            "Сума від",
            "Сума до",
            "Дата від (РРРР-ММ-ДД)",
            "Дата до (РРРР-ММ-ДД)",
        ],
    },
    "3": {
        "name": "totals",
        "title": "Підсумки операцій клієнтів",
        "headers": ["Код", "ПІБ", "Валюта", "Кількість операцій", "Загальна сума"],
        "filters": [
            "ПІБ, шаблон LIKE (наприклад, Мороз%)",
            "Дата від (РРРР-ММ-ДД)",
            "Дата до (РРРР-ММ-ДД)",
            "Найменша кількість операцій",
        ],
    },
}


class Controller:
    """Отримує вибір користувача та поєднує View і Model."""

    def __init__(self, model, view):
        self.model = model
        self.view = view

    def run(self):
        items = [f"{number}. {table['title']}" for number, table in TABLES.items()]
        while True:
            choice = self.view.show_menu("Головне меню", items + ["5. Згенерувати дані", "6. Пошук", "0. Вихід"])
            if choice in TABLES:
                self.table_menu(TABLES[choice])
            elif choice == "5":
                self.choose("Генерація даних", TABLES, self.generate_rows)
            elif choice == "6":
                self.choose("Пошук", SEARCHES, self.search)
            elif choice == "0":
                return

    def table_menu(self, table):
        while True:
            choice = self.view.show_menu(
                table["title"],
                ["1. Переглянути", "2. Додати", "3. Редагувати", "4. Вилучити", "0. Назад"],
            )
            try:
                if choice == "1":
                    self.view.show_table(table["headers"], self.model.get_rows(table["name"]))
                elif choice == "2":
                    self.add_row(table)
                elif choice == "3":
                    key = self.ask_values(table["key"])
                    values = self.ask_values(table["fields"])
                    self.show_result(self.model.update_row(table["name"], values, key))
                elif choice == "4":
                    key = self.ask_values(table["key"])
                    self.show_result(self.model.delete_row(table["name"], key))
                elif choice == "0":
                    return
            except ModelError as error:
                self.view.show_message(f"Помилка. {error}")

    def choose(self, title, options, action):
        """Показує меню з таблицями або пошуками та виконує вибрану дію."""
        items = [f"{number}. {option['title']}" for number, option in options.items()]
        while True:
            choice = self.view.show_menu(title, items + ["0. Назад"])
            if choice == "0":
                return
            if choice in options:
                try:
                    action(options[choice])
                except ModelError as error:
                    self.view.show_message(f"Помилка. {error}")

    def generate_rows(self, table):
        count = self.view.ask("Скільки записів згенерувати")
        row_count = self.model.generate_rows(table["name"], count)
        self.view.show_message(f"Згенеровано записів: {row_count}.")

    def search(self, search):
        rows, milliseconds = self.model.search(search["name"], self.ask_values(search["filters"]))
        self.view.show_table(search["headers"], rows[:20])
        self.view.show_message(f"Знайдено: {len(rows)}. Показано не більше 20.")
        self.view.show_message(f"Час виконання запиту: {milliseconds:.2f} мс.")

    def add_row(self, table):
        labels = table["fields"]
        if table["name"] == "client_accounts":  # тут коди вводить користувач, а не база
            labels = table["key"] + labels
        self.model.add_row(table["name"], self.ask_values(labels))
        self.view.show_message("Запис додано.")

    def ask_values(self, labels):
        return [self.view.ask(label) for label in labels]

    def show_result(self, row_count):
        self.view.show_message("Готово." if row_count else "Запису з таким кодом немає.")
