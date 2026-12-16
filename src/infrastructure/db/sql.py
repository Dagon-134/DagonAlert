import logging

from dataclasses import asdict

import psycopg
from psycopg.types.json import Jsonb

from src.infrastructure.db.entities.user import User
from src.infrastructure.db.entities.timer import Timer

class Repo:
    def __init__(self, connect):
        if connect is None:
            raise ValueError("Переменная окружения TABLE не задана!")
        self.connect = psycopg.connect(connect)

    def get_user_id(self, user: User | int):
        with self.connect.cursor() as cursor:
            try:
                if isinstance(user, int):
                    cursor.execute("""SELECT user_id FROM users WHERE tg_id = %s""", (user,))
                    user_id = cursor.fetchall()
                    if user_id[0] is None:
                        return None
                    return user_id[0][0]
                cursor.execute("""SELECT user_id FROM users WHERE tg_id = %s""", (user.tg_id,))
                user_id = cursor.fetchall()
                logging.info(user_id)
                if user_id[0] is None:
                    return None
                return user_id[0][0]
            except IndexError:
                logging.error(f'ОШИБКА в get_user_id, не получилось найти пользователя с {user.tg_id}')
                return None

    def isUserExist(self, user: User) -> bool | None:
        with self.connect.cursor() as cursor:
            try:
                cursor.execute("""SELECT tg_id FROM users WHERE tg_id = %s""", (user.tg_id,))
                id = cursor.fetchall()
                logging.info(id)
                if id[0] is None:
                    return None
                return True
            except IndexError:
                return None

    def addUser(self, user: User):
        with self.connect.cursor() as cursor:
            cursor.execute("""INSERT INTO users(tg_id, user_name) VALUES(%s, %s)""", (user.tg_id, user.name))
            self.connect.commit()

    def getTgId(self):
        with self.connect.cursor() as cursor:
            try:
                cursor.execute("""SELECT tg_id FROM users""")
                tg_id_all_users = cursor.fetchall()
                list_og_tgid = []
                logging.info(tg_id_all_users)
                for i in tg_id_all_users:
                    list_og_tgid.append(i[0])
                logging.info(f"Список всех пользователей: {list_og_tgid}")
                return list_og_tgid
            except IndexError:
                logging.error(f'ОШИБКА в getTgId, Список пользоваетлей пуст!')
                return

    def changeTimerSettings(self, new_cust: bool, user: User, timer):
        with self.connect.cursor() as cursor:
            user_id = self.get_user_id(user)
            if timer == "15m":
                cursor.execute(
                    """UPDATE timer SET "15m_timer" = %s WHERE user_id = %s""",
                    (Jsonb(new_cust), user_id),
                )
                self.connect.commit()
            if timer == "1h":
                cursor.execute(
                    """UPDATE timer SET "1h_timer" = %s WHERE user_id = %s""",
                    (Jsonb(new_cust), user_id),
                )
                self.connect.commit()
            if timer == "4h":
                cursor.execute(
                    """UPDATE timer SET "4h_timer" = %s WHERE user_id = %s""",
                    (Jsonb(new_cust), user_id),
                )
                self.connect.commit()

    def getTimerSettings(self, user: User):
        with self.connect.cursor() as cursor:
            user_id = self.get_user_id(user)
            cursor.execute("""SELECT "15m_timer", "1h_timer", "4h_timer" FROM timer WHERE user_id = %s""", (user_id,))
            results = cursor.fetchall()
            return results[0]

    def isTimerExists(self, user: User) -> bool | None:
        with self.connect.cursor() as cursor:
            try:
                user_id = self.get_user_id(user)
                cursor.execute("""SELECT "15m_timer", "1h_timer", "4h_timer" FROM timer WHERE user_id = %s""", (user_id,))
                is_timer_exist = cursor.fetchall()
                if is_timer_exist == [({}, {}, {})] or is_timer_exist == []:
                    return None
                return True
            except IndexError:
                logging.error(f'ОШИБКА в isTimerExists, список таймеров выводит: {is_timer_exist}')

    def addTimer(self, user: User, timer: Timer | list[Timer]):
        with self.connect.cursor() as cursor:
            user_id = self.get_user_id(user)
            cursor.execute("""INSERT INTO timer(user_id, "15m_timer", "1h_timer", "4h_timer") VALUES(%s, %s, %s, %s)""", 
                            (user_id, Jsonb(asdict(timer[0])), Jsonb(asdict(timer[1])), Jsonb(asdict(timer[2]))))
            self.connect.commit()

    def addForexSettings(self, user: User):
        with self.connect.cursor() as cursor:
            user_id = self.get_user_id(user)
            cursor.execute("""INSERT INTO forex(user_id) VALUES(%s)""", (user_id,))
            self.connect.commit()

    def isForexExist(self, user: User) -> bool | None:
        with self.connect.cursor() as cursor:
            try:
                user_id = self.get_user_id(user)
                cursor.execute("""SELECT binance, bybit FROM forex WHERE user_id = %s""", (user_id,))
                answer = cursor.fetchall()
                if answer == []:
                    return None
                return True
            except IndexError:
                logging.error(f'ОШИБКА в isForexExist, answer выводит: {answer}')
                return None

    def getForexSettings(self, user: User | int):
        with self.connect.cursor() as cursor:
            user_id = self.get_user_id(user)
            cursor.execute("""SELECT binance, bybit FROM forex WHERE user_id = %s""", (user_id,))
            answer = cursor.fetchall()
            return answer

    def changeForexSettings(self, user: User, new_cust, forex):
        with self.connect.cursor() as cursor:
            user_id = self.get_user_id(user)
            logging.info('Начинаю менять настройку бирж')
            if forex == 'Binance':
                cursor.execute("""UPDATE forex SET binance = %s WHERE user_id = %s""", (new_cust, user_id))
                self.connect.commit()
            else:
                cursor.execute("""UPDATE forex SET bybit = %s WHERE user_id = %s""", (new_cust, user_id))
                self.connect.commit()
