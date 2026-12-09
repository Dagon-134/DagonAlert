    
def get_answer(results):
    a = []
    list_for_answer = []

    for result in results:
        a += result 

    for result in a:
        symbol = result.symbol

        for density in result.densities[0]:
            text = f'{symbol} цена: {density.price} плотность: {density.density:,.0f}$'
            list_for_answer.append(text)

    answer = f'⚡️Список плотностей:\n\n{'\n'.join(list_for_answer)}'

    return answer