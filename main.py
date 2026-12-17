import psycopg

from controller import Controller
from model import Model
from view import View

try:
    Controller(Model(), View()).run()
except psycopg.OperationalError:
    print("Не вдалося підключитися до бази. Перевірте файл .env.")
