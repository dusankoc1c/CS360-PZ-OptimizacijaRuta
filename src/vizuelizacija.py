""" Crtanje lokacija i rute """

import matplotlib.pyplot as plt
from src.generator import generateMatrix, generateClusters
from src.problem import napravi_matricu_rastojanja, duzina_rute, pocetna_ruta
from src.algoritmi import hill_climbing, simulated_annealing

import matplotlib
matplotlib.use("TkAgg")     # otvara poseban prozor koji podrzava animaciju
import matplotlib.pyplot as plt

def nacrtaj_rutu(axis, locations, route, title):

    x_values = []
    y_values = []
    i = 0

    for i in range(len(route)):
        x_values.append(locations[route[i]][0])
        y_values.append(locations[route[i]][1])

    axis.plot(x_values, y_values, "o-", color="steelblue")

    axis.plot(locations[0][0], locations[0][1], "s", color="red", markersize=12, label="Magacin")

    for i in range(len(locations)):
        axis.annotate(str(i), locations[i], textcoords="offset points", xytext=(6, 6))

    axis.set_title(title)
    axis.set_aspect("equal")
    axis.legend()

def ima_liniju(route, a, b):
    for i in range(len(route) - 1):
        if route[i] == a and route[i + 1] == b:
            return True
        if route[i] == b and route[i + 1] == a:
            return True
    return False


def animiraj_rutu(locations, matrix, route_history, pause):
    figure, axis = plt.subplots(figsize=(8, 8))

    for step in range(len(route_history)):
        if not plt.fignum_exists(figure.number):
            return

        route = route_history[step]
        length = duzina_rute(route, matrix)

        axis.clear()
        title = "Poboljsanje " + str(step) + " / " + str(len(route_history) - 1)
        title = title + ", duzina: " + str(round(length, 1))
        nacrtaj_rutu(axis, locations, route, title)

        if step > 0:
            for i in range(len(route) - 1):
                if not ima_liniju(route_history[step - 1], route[i], route[i + 1]):
                    start = locations[route[i]]
                    end = locations[route[i + 1]]
                    axis.plot([start[0], end[0]], [start[1], end[1]], color="green", linewidth=4)

        plt.pause(pause)

    plt.show()

def animiraj_sa(locations, result, pause):
    figure, axes = plt.subplots(1, 2, figsize=(14, 6))
    snapshots = result["snapshots"]
    history = result["history"]

    for step in range(len(snapshots)):
        if not plt.fignum_exists(figure.number):
            return

        snapshot = snapshots[step]
        iteration = snapshot["iteration"]

        axes[0].clear()
        title = "Temperatura: " + str(round(snapshot["temperature"], 1))
        title = title + ", duzina: " + str(round(snapshot["length"], 1))
        nacrtaj_rutu(axes[0], locations, snapshot["route"], title)

        axes[1].clear()
        axes[1].plot(history[0:iteration + 1], color="darkorange")
        axes[1].set_xlim(0, len(history))
        axes[1].set_ylim(0, max(history) * 1.05)
        axes[1].set_xlabel("Iteracija")
        axes[1].set_ylabel("Duzina trenutne rute")
        axes[1].set_title("Duzina kroz iteracije")

        plt.pause(pause)

    axes[0].clear()
    nacrtaj_rutu(axes[0], locations, result["route"], "Najbolja ruta: " + str(round(result["length"], 1)))
    plt.show()


if __name__ == "__main__":
    from src.algoritmi import hill_climbing

    num_locations = 30
    locations = generateMatrix(num_locations, 42)
    matrix = napravi_matricu_rastojanja(locations)
    start_route = pocetna_ruta(num_locations, 42)

    algorithm = "HC"

    if algorithm == "HC":
        result = hill_climbing(start_route, matrix, "dva_opt", 1)
        animiraj_rutu(locations, matrix, result["route_history"], 0.7)
    else:
        result = simulated_annealing(start_route, matrix, "dva_opt", 1)
        animiraj_sa(locations, result, 0.2)