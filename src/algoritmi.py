
import random
import time
from src.problem import duzina_rute
from src.susedi import make_neighbour
import math


def hill_climbing(start_route, matrix, operator, seed, max_iterations=100000, max_no_improvements=5000):
    generator = random.Random(seed)
    iteration = 0
    no_improvement = 0
    start_time = time.perf_counter()

    current_route = start_route.copy()
    current_len = duzina_rute(current_route, matrix)
    history = [current_len]
    route_history = [current_route]

    while iteration < max_iterations and no_improvement < max_no_improvements:
        neighbour = make_neighbour(current_route, operator, generator)
        neighbour_len = duzina_rute(neighbour, matrix)

        if neighbour_len < current_len - 0.000001:
            current_route = neighbour
            current_len = neighbour_len
            no_improvement = 0
            route_history.append(current_route)  # NOVO
        else:
            no_improvement += 1

        history.append(current_len)
        iteration += 1

    return {
        "route": current_route,
        "length": current_len,
        "time": time.perf_counter() - start_time,
        "iterations": iteration,
        "history": history,
        "route_history": route_history
    }


if __name__ == "__main__":
    import matplotlib.pyplot as plt
    from src.generator import generateMatrix
    from src.problem import napravi_matricu_rastojanja, pocetna_ruta, tsp_check
    from src.vizuelizacija import nacrtaj_rutu

    num_locations = 30
    locations = generateMatrix(num_locations, 42)
    matrix = napravi_matricu_rastojanja(locations)
    start_route = pocetna_ruta(num_locations, 42)
    start_length = duzina_rute(start_route, matrix)

    print("Pocetna duzina:", round(start_length, 1))

    for operator in ["swap", "insert", "dva_opt"]:
        result = hill_climbing(start_route, matrix, operator, 1)
        print(operator, "->", round(result["length"], 1),
              "| iteracija:", result["iterations"],
              "| validna:", tsp_check(result["route"], num_locations))

    figure, axes = plt.subplots(1, 2, figsize=(13, 6))
    nacrtaj_rutu(axes[0], locations, start_route, "Pocetna: " + str(round(start_length, 1)))
    nacrtaj_rutu(axes[1], locations, result["route"], "Hill Climbing: " + str(round(result["length"], 1)))
    plt.show()