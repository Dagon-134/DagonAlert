import logging
from dataclasses import asdict

import pytest

from src.infrastructure.db.entities.timer import Timer
from src.infrastructure.db.entities.user import User


### Проверка на получения user-id пользователя
@pytest.mark.asyncio
async def test_get_user_id(mock_repo):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    user = User(tg_id=123456, name="Dagon")

    #Проверка №1: пользователь етсь в бд -> получаем user_id 
    mock_cursor.fetchall.return_value = [(123,)]
    result = await repo.get_user_id(user)
    assert result == 123
    mock_cursor.execute.assert_called_once_with(
        "SELECT user_id FROM users WHERE tg_id = %s",
        (user.tg_id,)
    )

    #Проверка №2: пользователя нет в бд -> получаем None
    mock_cursor.fetchall.return_value = []
    result = await repo.get_user_id(user)
    assert result is None


@pytest.mark.asyncio
### Проверка на наличие пользователя в бд
async def test_isUserExist(mock_repo):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    user = User(tg_id=123444, name='heideshu')

    #Проверка №1: пользователь етсь в дб -> True
    mock_cursor.fetchall.return_value = [(124,)]
    result = await repo.isUserExist(user)
    assert result is True
    mock_cursor.execute.assert_called_once_with(
        "SELECT tg_id FROM users WHERE tg_id = %s",
        (user.tg_id,)
    )

    #Проверка №2: пользователя нет в бд -> получаем None
    mock_cursor.fetchall.return_value = []
    result = await repo.isUserExist(user)
    logging.info(result)
    assert result is None


### ПРоверка на добавление пользователя в бд
@pytest.mark.asyncio
async def test_addUser(mock_repo):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    #Тест на добавление пользователя в бд
    user = User(tg_id=123456, name="Dagon")
    await repo.addUser(user)
    mock_cursor.execute.assert_called_once_with(
        "INSERT INTO users(tg_id, user_name) VALUES(%s, %s)",
        (user.tg_id, user.name)
    )


### Проверка изменения настроек таймера в бд
@pytest.mark.asyncio
async def test_changeTimerSettings(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=11
    )

    user = User(tg_id=456003, name='The Universe is and We are')
    timer_15m = {'timer': '15m', 'token': '', 'isTimer': False}
    timer_1h = {'timer': '1h', 'token': '12313_timer_1h_qweqwe', 'isTimer': True}
    timer_4h = {'timer': '4h', 'token': '', 'isTimer': False}

    #Проверка 15 минут
    await repo.changeTimerSettings(timer=timer_15m, user=user)

    call_15m = mock_cursor.execute.call_args_list[0]
    assert call_15m.args[0] == 'UPDATE timer SET "15m_timer" = %s WHERE user_id = %s'
    assert call_15m.args[1][0].obj == timer_15m
    assert call_15m.args[1][1] == 11

    #Проверка 1 часа
    await repo.changeTimerSettings(timer=timer_1h, user=user)
    call_1h = mock_cursor.execute.call_args_list[1]
    assert call_1h.args[0] == 'UPDATE timer SET "1h_timer" = %s WHERE user_id = %s'
    assert call_1h.args[1][0].obj == timer_1h
    assert call_1h.args[1][1] == 11

    #Проверка 4 часов 
    await repo.changeTimerSettings(timer=timer_4h, user=user)
    call_4h = mock_cursor.execute.call_args_list[2]
    assert call_4h.args[0] == 'UPDATE timer SET "4h_timer" = %s WHERE user_id = %s'
    assert call_4h.args[1][0].obj == timer_4h
    assert call_4h.args[1][1] == 11

    assert mock_cursor.execute.await_count == 3


### Проверка на получепние настроек таймера на данный момент в бд
@pytest.mark.asyncio
async def test_getTimerSettings(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=12
    )
    user = User(tg_id=000000, name="Nobody")

    mock_cursor.fetchall.return_value = [({'timer': '15m', 'token': '', 'isTimer': False}, 
                                          {'timer': '1h', 'token': '12313_timer_1h_qweqwe', 'isTimer': True},
                                          {'timer': '4h', 'token': '', 'isTimer': False}
                                        )]

    result = await repo.getTimerSettings(user)
    assert result == ({'timer': '15m', 'token': '', 'isTimer': False}, 
                                          {'timer': '1h', 'token': '12313_timer_1h_qweqwe', 'isTimer': True},
                                          {'timer': '4h', 'token': '', 'isTimer': False}
                                        )
    mock_cursor.execute.assert_called_once_with(
        'SELECT "15m_timer", "1h_timer", "4h_timer" FROM timer WHERE user_id = %s',
        (12,)
    )


### Проверка на наличие настроек в бд
@pytest.mark.asyncio
async def test_isTimerExists(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=46
    )
    user = User(tg_id=411960, name="Albert Camus")

    #Проверка №1: таймер есть в бд -> получаем True
    mock_cursor.fetchall.return_value = [({'timer': '15m', 'token': '', 'isTimer': False}, 
                                              {'timer': '1h', 'token': '12313_timer_1h_qweqwe', 'isTimer': True},
                                              {'timer': '4h', 'token': '', 'isTimer': False}
                                            )]
    result = await repo.isTimerExists(user)
    assert result == True
    mock_cursor.execute.assert_called_once_with(
        'SELECT "15m_timer", "1h_timer", "4h_timer" FROM timer WHERE user_id = %s', (46,)
    )

    #Проверка №2: таймера нет в бд -> получаем None
    mock_cursor.fetchall.return_value = []
    result = await repo.isTimerExists(user)
    assert result == None


### Проверка на добавление настроек таймера в бд
@pytest.mark.asyncio
async def test_addTimer(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=42
    )
    user = User(tg_id=42, name="What`s the poin?")

    timer_15m = Timer(timer='15m', isTimer=False, token='')
    timer_1h = Timer(timer='1h', isTimer=False, token='')
    timer_4h = Timer(timer='4h', isTimer=False, token='')

    await repo.addTimer(user, [timer_15m, timer_1h, timer_4h])

    call = mock_cursor.execute.call_args

    assert call.args[0] == (
        'INSERT INTO timer(user_id, "15m_timer", "1h_timer", "4h_timer") '
        'VALUES(%s, %s, %s, %s)'
    )
    assert call.args[1][0] == 42
    assert call.args[1][1].obj == asdict(timer_15m)
    assert call.args[1][2].obj == asdict(timer_1h)
    assert call.args[1][3].obj == asdict(timer_4h)

    mock_cursor.execute.assert_called_once()


### Проверка на добавление настроек(default) бирж в бд
@pytest.mark.asyncio
async def test_addForexSettings(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=17
    )
    user = User(tg_id=11234567, name="BoJack")
    await repo.addForexSettings(user)
    mock_cursor.execute.assert_called_once_with(
        "INSERT INTO forex(user_id) VALUES(%s)", 
        (17,)
    )


### Провекрка есть ли настройка бирж в бд
@pytest.mark.asyncio
async def test_isForexExists(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=1
    )
    user = User(tg_id=500, name="Every second coutns")

    #Проверка №1: настройка бирж есть в бд -> получаем True
    mock_cursor.fetchall.return_value = [(True, False)]
    result = await repo.isForexExists(user)
    assert result == True
    mock_cursor.execute.assert_called_once_with(
        "SELECT binance, bybit FROM forex WHERE user_id = %s", (1,)
    )

    #Проверка №2: настроки бирж нет в бд -> поулчаем None
    mock_cursor.fetchall.return_value = []
    result = await repo.isForexExists(user)
    assert result == None


### Проврка получения настроек бирж на данный момент в бд
@pytest.mark.asyncio
async def test_getForexSettings(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=37
    )
    user = User(tg_id=100, name="It`s never too late")

    mock_cursor.fetchall.return_value = [(True, False)]
    result = await repo.getForexSettings(user)
    assert result == [(True, False)]
    mock_cursor.execute.assert_called_once_with(
        "SELECT binance, bybit FROM forex WHERE user_id = %s", (37,)
    )


### Проверка на изменение настроек бирж в бд
@pytest.mark.asyncio
async def test_changeForexSettings(mock_repo, mocker):
    repo, mock_pool, mock_connection, mock_cursor = mock_repo

    mocker.patch.object(
        repo,
        "get_user_id",
        return_value=10
    )
    user = User(tg_id=123456, name="Dagon")

    # Проверка Binance
    await repo.changeForexSettings(user, True, 'Binance')

    # Проверка ByBit
    await repo.changeForexSettings(user, False, 'ByBit')

    assert mock_cursor.execute.call_args_list == [
        mocker.call(
            "UPDATE forex SET binance = %s WHERE user_id = %s",
            (True, 10)
        ),
        mocker.call(
            "UPDATE forex SET bybit = %s WHERE user_id = %s",
            (False, 10)
        )
    ]

    assert mock_cursor.execute.await_count == 2