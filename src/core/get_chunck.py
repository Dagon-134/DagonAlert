def get_chunks(list, size=100):
    for i in range(0, len(list), size):
        yield list[i : i + size]
