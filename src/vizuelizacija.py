""" Crtanje lokacija i rute """

import matplotlib.pyplot as plt
from src.generator import generateMatrix, generateClusters
from src.problem import napravi_matricu_rastojanja, duzina_rute, pocetna_ruta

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
if __name__ == "__main__":
    from src.algoritmi import hill_climbing

    num_locations = 30
    locations = generateMatrix(num_locations, 42)
    matrix = napravi_matricu_rastojanja(locations)
    start_route = pocetna_ruta(num_locations, 42)

    result = hill_climbing(start_route, matrix, "dva_opt", 1)
    animiraj_rutu(locations, matrix, result["route_history"], 0.7)