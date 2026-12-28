""" Crtanje lokacija i rute """

import matplotlib.pyplot as plt
from src.generator import generateMatrix, generateClusters
from src.problem import napravi_matricu_rastojanja, duzina_rute, pocetna_ruta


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


if __name__ == "__main__":
    num_locations = 10
    seed = 19

    random_locations = generateMatrix(num_locations, seed)
    cluster_locations = generateClusters(num_locations, 3, seed)

    route = pocetna_ruta(num_locations, seed)
    random_length = duzina_rute(route, napravi_matricu_rastojanja(random_locations))
    cluster_length = duzina_rute(route, napravi_matricu_rastojanja(cluster_locations))

    figure, axes = plt.subplots(1, 2, figsize=(13, 6))
    nacrtaj_rutu(axes[0], random_locations, route, "Nasumicne, duzina: " + str(round(random_length, 1)))
    nacrtaj_rutu(axes[1], cluster_locations, route, "Kvartovi, duzina: " + str(round(cluster_length, 1)))
    plt.show()