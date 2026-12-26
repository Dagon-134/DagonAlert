import pytest

from src.core.binance.order_book.density_detector import DensityDetector
from src.core.value_objects.density import Density
from src.core.value_objects.density_list import DensityList


@pytest.mark.asyncio
async def test_find_densities(mocker):

    # Создайм аргумент для функции
    list_of_glasses = [
        mocker.MagicMock(symbol="BTCUSDT", bids=[], asks=[(100.0, 10000.0)]),
        mocker.MagicMock(symbol="ETHUSDT", bids=[(20.0, 5000.0)], asks=[])
    ]


    detector = DensityDetector()
    mocker.patch.object(
        detector,
        "math_and_result",
        side_effect=[
            [],                                      # BTCUSDT bids (пусто)
            [Density(price=100.0, density=50000.0)], # BTCUSDT asks
            [Density(price=20.0, density=250000.0)], # ETHUSDT bids
            [],                                      # ETHUSDT asks (пусто)
        ],
    )     # Мокая функцию, чтобы та выдавала только один ответ
    result = await detector.find_densities(list_of_glasses)

    # Проверка, что функция вощвращает корректный ответ
    assert result[0] == DensityList(symbol='BTCUSDT', densities=[Density(price=100.0, density=50000.0)])
    assert result[1] == DensityList(symbol='ETHUSDT', densities=[Density(price=20.0, density=250000.0)])


@pytest.mark.asyncio
async def test_math_and_result():

    # Создаём шенератор списка, который создаёт список из 201 элементов. 
    # После обновляем 100-ый элемент делая его подходящим для входа в density
    sorted_list = [
        (100.0, 5.0)
        for _ in range(201)
    ]
    sorted_list[100] = (110.0, 5000.0)

    # Запускаем функцию
    density = DensityDetector()
    result = density.math_and_result(sorted_list)

    # Проверяем, что функция возварщает корректный результат
    assert result == [Density(price=110.0, density=550000.0)]