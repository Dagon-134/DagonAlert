import logging
from dataclasses import asdict

import psycopg
from psycopg_pool import AsyncConnectionPool
from psycopg.types.json import Jsonb

from src.infrastructure.db.entities.timer import Timer
from src.infrastructure.db.entities.user import User


class Repo:
    def __init__(self, connect: str):
        if not connect:
            raise ValueError("Переменная окружения TABLE не задана!")
        self.pool = AsyncConnectionPool(
            conninfo=connect,
            min_size=1,
            max_size=10,
            open=False
        )


    async def connect_db(self):
        await self.pool.open()
        await self.pool.wait()
        logging.info("Пул базы данных успешно открыт")

    async def close_connect_db(self):
        await self.pool.close()
        logging.info('Пул базы данных закрыт')

    async def get_user_id(self, user: User):
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT user_id FROM users WHERE tg_id = %s""", (user.tg_id,))
                user_id = await cursor.fetchall()
                logging.info(user_id)
                if user_id == []:
                    logging.error(f'Пользователя {user.tg_id} : {user.name} нет в базе данных')
                    return None
                return user_id[0][0]

    async def isUserExist(self, user: User) -> bool | None:
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT tg_id FROM users WHERE tg_id = %s""", (user.tg_id,))
                id = await cursor.fetchall()
                logging.info(id)
                if id == []:
                    logging.info(f'Пользователя {user.tg_id} : {user.name} нет в базе данных')
                    return None
                return True

    async def addUser(self, user: User):
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""INSERT INTO users(tg_id, user_name) VALUES(%s, %s)""", (user.tg_id, user.name))


    async def getTgId(self):
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT tg_id FROM users""")
                tg_id_all_users = await cursor.fetchall()
                list_og_tgid = []
                for i in tg_id_all_users:
                    await list_og_tgid.append(i[0])
                return list_og_tgid

    async def changeTimerSettings(self, timer, user: User):
        user_id = await self.get_user_id(user)

        if user_id is None:
            return

        columns = {
            "15m": '"15m_timer"',
            "1h": '"1h_timer"',
            "4h": '"4h_timer"'
        }

        column = columns.get(timer["timer"])

        if column is None:
            return
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    f"UPDATE timer SET {column} = %s WHERE user_id = %s",
                    (Jsonb(timer), user_id),
                )

    async def getTimerSettings(self, user: User):
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове getTimerSettings не получилось найти пользователя')
            return None
        
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT "15m_timer", "1h_timer", "4h_timer" FROM timer WHERE user_id = %s""", (user_id,))
                results = await cursor.fetchall()
                return results[0]

    async def isTimerExists(self, user: User) -> bool | None:
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове isTimerExists не получилось найти пользователя')
            return None
        
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT "15m_timer", "1h_timer", "4h_timer" FROM timer WHERE user_id = %s""", (user_id,))
                is_timer_exist = await cursor.fetchall()
                if is_timer_exist == []:
                    return None
                return True

    async def addTimer(self, user: User, timer: Timer | list[Timer]):
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове addTimer не получилось найти пользователя')
            return None
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""INSERT INTO timer(user_id, "15m_timer", "1h_timer", "4h_timer") VALUES(%s, %s, %s, %s)""", 
                                (user_id, Jsonb(asdict(timer[0])), Jsonb(asdict(timer[1])), Jsonb(asdict(timer[2]))))

    async def addForexSettings(self, user: User):
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове addForexSettings не получилось найти пользователя')
            return None
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""INSERT INTO forex(user_id) VALUES(%s)""", (user_id,))

    async def isForexExists(self, user: User) -> bool | None:
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове isForexExists не получилось найти пользователя')
            return None
        
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT binance, bybit FROM forex WHERE user_id = %s""", (user_id,))
                answer = await cursor.fetchall()
                if answer == []:
                    return None
                return True

    async def getForexSettings(self, user: User):
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове getForexSettings не получилось найти пользователя')
            return None
        
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""SELECT binance, bybit FROM forex WHERE user_id = %s""", (user_id,))
                answer = await cursor.fetchall()
                return answer

    async def changeForexSettings(self, user: User, new_cust, forex):
        user_id = await self.get_user_id(user)

        if user_id is None:
            logging.error('ОШИБКА: при вызове isTimerExists не получилось найти пользователя')
            return None

        column = "binance" if forex == "Binance" else "bybit"
        
        async with self.pool.connection() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(f"UPDATE forex SET {column} = %s WHERE user_id = %s", (new_cust, user_id))


