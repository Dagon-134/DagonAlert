import logging

logger = logging.getLogger(__name__)

from src.core.value_objects.dentity import Density
from src.core.value_objects.dentity_list import DensityList
from src.core.value_objects.glass import Glass


class DensityDetector:

    #Функция проходит по одной стороне стакана(bid или ask). Проходится по каждому уровню, пытается найти большую плотность
    def math_and_result(self, sorted_list):
        densities = [] # Итоговый список плотностей

        for index, level in enumerate(sorted_list): # Проходимся по списку

            if index < 100 or index + 100 >= len(sorted_list):
                continue

            count_usdt = float(level[0]) * float(level[1]) # level[0] - цена, level[1] - заявка в монетах

            first_five = [
                float(level[0]) * float(level[1])
                for level in sorted_list[index - 100 : index]
            ] # Беру первые 5 заявок снизу. Для каждой нахожу сумму в USDT

            next_five = [
                float(level[0]) * float(level[1])
                for level in sorted_list[index + 1 : index + 101]
            ] # Беру первые 5 заявок сверху. Для каждой нахожу сумму в USDT

            neighbors = first_five + next_five # Складываю по 5 близжаших заявок с двух сторон
            average = sum(neighbors) / len(neighbors) # Нахождение среднего
            threshold = max(500000.0, average * 7) # Обозначение правила: 1)Плотность должна быть не меньше 10 000 USDT; 2)Плотность должна бать в 5 раз больше чем average

            if count_usdt >= threshold: # Если взятая заявка для проверки проходит правило - добавляем в densities
                density = Density(
                    price=level[0],
                    density=round(count_usdt, 2)
                )
                densities.append(density)
        return densities

    #Функция взаимодействует с math_and_result, передавая ей отсортированный список какой-либо стороны. После возвращает список найденых плотностей
    async def find_densities(self, glasses: list[Glass]):
        logger.info('Начинаю выполнять find_densities')
        result = []
        for glass in glasses:
            symbol = glass.symbol
            bids = glass.bids
            asks = glass.asks
            densities = []
            sorted_list_bids = []
            sorted_list_asks = []

            #Сортировка для bid
            if bids is not None:
                sorted_list_bids = sorted(
                    bids, reverse=True, key=lambda level: float(level[0])
                )

            #Сортировка для ask
            if asks is not None:
                sorted_list_asks = sorted(
                    asks, key=lambda level: float(level[0])
                )

            densities = [
                self.math_and_result(sorted_list_bids) +
                self.math_and_result(sorted_list_asks)
            ]

            density_list = DensityList(
                symbol=symbol,
                densities=densities
            )

            if density_list != DensityList(
                symbol=symbol,
                densities=[[]]
            ) or density_list == []:
        
                result.append(density_list)

        return result
