class View:
    """Показує дані на екрані та запитує їх у користувача."""

    def show_message(self, message):
        print(message)

    def show_menu(self, title, items):
        print(f"\n=== {title} ===")
        for item in items:
            print(item)
        return input("Ваш вибір: ").strip()

    def ask(self, prompt):
        return input(f"{prompt}: ").strip() or None

    def show_table(self, headers, rows):
        lines = [headers] + [["" if value is None else str(value) for value in row] for row in rows]
        widths = [max(map(len, column)) for column in zip(*lines)]
        for line in lines:
            print(" | ".join(value.ljust(width) for value, width in zip(line, widths)))
