def get_answer(results):
    list_for_answer = []

    for result in results[0]:
        symbol = result.symbol

        for density in result.densities:
            text = f"{symbol} цена: {density.price} плотность: {density.density:,.0f}$"
            list_for_answer.append(text)

    answer = f"⚡️Список плотностей:\n\n{'\n'.join(list_for_answer)}"

    return answer
