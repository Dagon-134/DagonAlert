class DensityDetector:
    def __init__(self, multiplier, min_value, neighbor_count):
        self.multiplier = multiplier
        self.min_value = min_value
        self.neighbor_count = neighbor_count

    def math_and_result(self, sorted_list):
        densities = []
        for index, level in enumerate(sorted_list):
            if index < 5 or index > len(sorted_list) - 6:
                continue
            count_usdt = float(level[0]) * float(level[1])
            first_five = [
                float(level[0]) * float(level[1])
                for level in sorted_list[index - 5 : index]
            ]
            next_five = [
                float(level[0]) * float(level[1])
                for level in sorted_list[index + 1 : index + 6]
            ]
            neighbors = first_five + next_five
            average = sum(neighbors) / len(neighbors)
            threshold = max(10000.0, average * 5)
            if count_usdt >= threshold:
                densities.append({"price": level[0], "density": count_usdt})
        return densities

    def find_densities(self, levels, side):
        if side == "bids":
            sorted_list = sorted(
                levels, reverse=True, key=lambda level: float(level[0])
            )
            return self.math_and_result(sorted_list)
        else:
            sorted_list = sorted(levels, key=lambda level: float(level[0]))
            return self.math_and_result(sorted_list)
