
import random
import time
from src.problem import duzina_rute
from src.susedi import make_neighbour
import math
import itertools

def brute_force(matrix):
    num_locations = len(matrix)
    best_route = None
    best_len = float("inf")
    iteration = 0
    start_time = time.perf_counter()

    if num_locations > 11:
        raise ValueError("Brute force radi za najvise 11 lokacija.")

    for order in itertools.permutations(range(1, num_locations)):
        route = [0] + list(order) + [0]
        length = duzina_rute(route, matrix)

        if length < best_len:
            best_len = length
            best_route = route

        iteration += 1

    return {
        "route": best_route,
        "length": best_len,
        "time": time.perf_counter() - start_time,
        "iterations": iteration
    }

def simulated_annealing(start_route, matrix, operator, seed,
                        start_temperature=100, cooling=0.9995, min_temperature=0.1):
    generator = random.Random(seed)
    temperature = start_temperature
    iteration = 0
    worse_accepted = 0
    start_time = time.perf_counter()

    current_route = start_route.copy()
    current_len = duzina_rute(current_route, matrix)
    history = [current_len]     # duzina kroz iteracije, za grafikon
    snapshots = []              # snimci rute, za animaciju

    best_route = current_route
    best_len = current_len

    while temperature > min_temperature:
        if iteration % 150 == 0:
            snapshots.append({
                "iteration": iteration,
                "route": current_route,
                "length": current_len,
                "temperature": temperature
            })

        neighbour = make_neighbour(current_route, operator, generator)
        neighbour_len = duzina_rute(neighbour, matrix)
        difference = neighbour_len - current_len

        accept = False
        if difference < 0:
            accept = True
        else:
            probability = math.exp(-difference / temperature)
            if generator.random() < probability:
                accept = True
                worse_accepted += 1

        if accept:
            current_route = neighbour
            current_len = neighbour_len

        if current_len < best_len:
            best_route = current_route
            best_len = current_len

        temperature = temperature * cooling
        history.append(current_len)
        iteration += 1

    return {
        "route": best_route,
        "length": best_len,
        "time": time.perf_counter() - start_time,
        "iterations": iteration,
        "worse_accepted": worse_accepted,
        "history": history,
        "snapshots": snapshots
    }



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

    print("HC i SA, isti seed:")
    for seed in range(1, 6):
        hc = hill_climbing(start_route, matrix, "dva_opt", seed)
        sa = simulated_annealing(start_route, matrix, "dva_opt", seed)
        print("seed", seed, "| HC:", round(hc["length"], 1), "| SA:", round(sa["length"], 1),
              "| prihvacenih gorih:", sa["worse_accepted"],
              "| validna:", tsp_check(sa["route"], num_locations))

    print("Poredjenje sa optimumom:")
    for small_size in [8, 9, 10]:
        small_matrix = napravi_matricu_rastojanja(generateMatrix(small_size, 42))
        small_start = pocetna_ruta(small_size, 42)
        bf = brute_force(small_matrix)
        hc = hill_climbing(small_start, small_matrix, "dva_opt", 1)
        sa = simulated_annealing(small_start, small_matrix, "dva_opt", 1)
        print(small_size, "lokacija | optimum:", round(bf["length"], 1),
              "| HC:", round(hc["length"], 1), "| SA:", round(sa["length"], 1),
              "| BF ruta:", bf["iterations"], "| BF vreme:", round(bf["time"], 3), "s")

    figure, axes = plt.subplots(1, 2, figsize=(13, 6))
    nacrtaj_rutu(axes[0], locations, start_route, "Pocetna: " + str(round(start_length, 1)))
    nacrtaj_rutu(axes[1], locations, result["route"], "Hill Climbing: " + str(round(result["length"], 1)))
    plt.show()