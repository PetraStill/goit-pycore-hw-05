"""
    Цей скрипт реалізує асистента для роботи з контактами.
    Він дозволяє додавати, змінювати, виводити номер телефону для вказаного контакту та всі контакти.
    Програма працює в циклі, доки користувач не введе команду "close" або "exit".
    Контакти зберігаються в файлі contacts.json.
    Формат файлу:
    {
        "name": "phone",
        "name2": "phone2"
        ...
    }
    Приклад файлу:
    {
        "John": "1234567890",
        "Jane": "0987654321"
    }
"""

# ----------------------------------------------
# Імпортуємо необхідні модулі
# json - для роботи з JSON-файлами
# pathlib - для роботи з файлами і директоріями
# re - для регулярних виразів
# functools - для збереження метаданих оригінальної функції
# colorama - для кольорового виведення
import json
from pathlib import Path
import re
from functools import wraps
from colorama import Fore, init
init(autoreset=True)  # Кожен новий рядок буде виводитись кольором по замовчуванню

# Константа — шлях до файлу, де зберігаються контакти
CONTACTS_FILE = Path("contacts.json")

# Текст із підказками для користувача
HELP_TEXT = """\
Commands:
  hello
      Output: How can I help you?

  add <name> <phone>
      Example: add John 1234567890
      Output: Contact has been added.

  change <name> <new_phone>
      Example: change John 0987654321
      Output: Contact has been updated. або Contact is not found.

  phone <name>
      Example: phone John
      Output: <phone> або Contact is not found.

  all
      Output: All the contacts "<name>: <phone>" або "No contacts."

  help
      Display this text.

  close | exit
      Output: Goodbye! and the end of work.
"""


# -------------------------------------------------------------------
# Завантажуємо контакти з JSON-файлу, якщо він існує.
# Якщо файл не знайдено або пошкоджений — повертаємо порожній словник.
def load_contacts(path: Path = CONTACTS_FILE) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


# ------------------------------------------
# Нормалізуємо номер телефону:
#   - видаляємо всі символи, крім цифр і '+'
#   - додаємо міжнародний код, якщо потрібно
def normalize_phone(phone_number):
    pattern = r"[^\d\+]"
    clean_number = re.sub(pattern, "", phone_number)
    if clean_number.startswith("+"):
        pass
    elif clean_number.startswith("380"):
        clean_number = "+" + clean_number
    elif clean_number.startswith("80"):
        clean_number = "+3" + clean_number
    else:
        clean_number = "+38" + clean_number
    return clean_number


# ----------------------------------------
# Зберігаємо словник контактів у файл JSON
def save_contacts(contacts: dict, path: Path = CONTACTS_FILE) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(contacts, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------
# Розбираємо введення користувача:
# повертаємо команду (у нижньому регістрі) і список аргументів
def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


# -------------------------------------------------------------
# Перехоплюємо типові помилки користувача і повертаємо підказки.
def input_error(func):
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"{Fore.YELLOW}{e.args[0] if e.args else 'Invalid phone number.'}"
        except IndexError as e:
            return f"{Fore.YELLOW}{e.args[0] if e.args else 'Enter contact name.'}"
        except KeyError as e:
            return f"{Fore.YELLOW}{e.args[0] if e.args else 'Contact is not found.'}"
    return inner


# --------------------------------------------------------
# Додаємо новий контакт у словник (або оновлюємо існуючий)
@input_error
def add_contact(args, contacts):
    if len(args) != 2:
        raise IndexError("Enter name and phone please.")

    name, phone = args
    digits = re.sub(r"\D", "", phone)

    if len(digits) < 9:
        raise ValueError("Invalid phone number.")

    phone = normalize_phone(phone)
    contacts[name] = phone    
    save_contacts(contacts)
    return f"{Fore.GREEN}Contact has been added."


# -------------------------------------------------
# Змінюємо існуючий у файлі номер телефону контакту
@input_error
def change_contact(args, contacts):
    if len(args) != 2:
        raise IndexError("Enter name and new phone please.")

    name, phone = args

    if name not in contacts:
        raise KeyError("Contact is not found.")

    digits = re.sub(r"\D", "", phone)
    if len(digits) < 9:
        raise ValueError("Invalid phone number.")

    phone = normalize_phone(phone)
    contacts[name] = phone
    save_contacts(contacts)
    return f"{Fore.GREEN}Contact has been updated."


# ---------------------------------
# Виводимо номер телефону за іменем
@input_error
def show_phone(args, contacts):
    if len(args) != 1:
        raise IndexError("Enter contact name.")
    name, = args
    if name not in contacts:
        raise KeyError("Contact is not found.")
    return f"{Fore.GREEN}{contacts[name]}"


# ---------------------------------------------------------------
# Виводимо усі збережені контакти або повідомлення, якщо їх немає
def show_all(contacts):
    if not contacts:
        return f"{Fore.RED}There are no contacts."
    return "\n".join(f"{n}: {p}" for n, p in contacts.items())


# -----------------------------------------------
# Основна функція — цикл взаємодії з користувачем
def main():
    contacts = load_contacts()
    print(f"{Fore.CYAN}Welcome to the assistant bot!")
    print(f"Enter '{Fore.MAGENTA}help{Fore.RESET}' to see the list of the commands.")
    while True:
        user_input = input("Enter a command: ").strip()
        if not user_input:
            print(f"{Fore.YELLOW}Invalid command. Enter '{Fore.MAGENTA}help' for reference.")
            continue

        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Goodbye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "help":
            print(HELP_TEXT)
        elif command == "add":
            print(add_contact(args, contacts))
        elif command == "change":
            print(change_contact(args, contacts))
        elif command == "phone":
            print(show_phone(args, contacts))
        elif command == "all":
            print(show_all(contacts))
        else:
            print(f"{Fore.YELLOW}Invalid command.{Fore.RESET} Enter '{Fore.MAGENTA}help{Fore.RESET}' for reference.")

# ---------------------------------------------------------------------------
# Виконати main() лише якщо файл запущено напряму, а не імпортовано як модуль
if __name__ == "__main__":
    main()
