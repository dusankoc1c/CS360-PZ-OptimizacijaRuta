""" reprezetnacije problema"""

import math
import random

def napravi_matricu_rastojanja(locations):
    num_locations = len(locations)
    matrix = []
    i=0
    j=0
    diff_x=0.0
    diff_y=0.0
    """pravi matricu rastojanja"""
    for i in range (num_locations):
        row = []
        for j in range(num_locations):
            row.append(0)
        matrix.append(row)

    #najkraci put izmedju dve tacke
    for i in range (num_locations):
        for j in range (num_locations):
            diff_x = locations[i][0] - locations[j][0]
            diff_y = locations[i][1] - locations[j][1]
            matrix[i][j] = math.sqrt(diff_x**2 + diff_y**2)
    return matrix

def duzina_rute(route, matrix):
    #racuna ukupnu duzinu rute - funckija cilja koju alg minimizuje
    sum_length = 0
    i =0;
    for i in range (len(route) - 1):
        sum_length += matrix[route[i]][route[i+1]]

    return sum_length

def tsp_check(route, num_locations):
    #pocinje u magacinu (0), zavrsava se u magacinu (0), svaka lokacija je tacno jednom posecena
    visited = []
    i =0

    if len(route) != num_locations +1:
        return False

    if route[0] != 0:
        return False
    if route[len(route)-1] != 0:
        return False

    for i in range (1, len(route)-1):
        if route[i] == 0:
            return False
        if route[i] in visited:
            return False
        if route[i] < 0 or route[i] >= num_locations:
            return False
        visited.append(route[i])

    return True

def pocetna_ruta(num_locations, seed):
    #pravi nasumicnu pocetnu rutu, krecu HC i SA
    generator = random.Random(seed)
    mid = []
    route = []
    i =0
    #lista svih lok osim magacina
    for i in range (1, num_locations):
        mid.append (i)

    generator.shuffle(mid)

    #dodavanje magacina na pocetak i kraj
    route.append(0)
    for i in range (len(mid)):
        route.append(mid[i])
    route.append(0)

    return route

if __name__ == "__main__":
    test_lokacije = [(0, 0), (3, 0), (3, 4), (0, 4)]
    test_matrica = napravi_matricu_rastojanja(test_lokacije)
    test_ruta = pocetna_ruta(len(test_lokacije), 42)

    print("Ruta:", test_ruta)
    print("Duzina:", duzina_rute(test_ruta, test_matrica))
    print("Validna:", tsp_check(test_ruta, len(test_lokacije)))
    print("Pravougaonik 0-1-2-3-0, ocekivano 14.0:", duzina_rute([0, 1, 2, 3, 0], test_matrica))
    print("Neispravna ruta [0, 1, 1, 3, 0]:", tsp_check([0, 1, 1, 3, 0], 4))