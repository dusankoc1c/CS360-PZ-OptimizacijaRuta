#susedna resenja, izmena trenutne rute da bude drugacija, koriste ih HC i SA

#swap menja dve random pozicje
#insert premesta jednu adresu na drugo mesto a ostale se pomere da popune rupu
#dva_opt obrce deo izmedju dve nasumicne pozicije

import random
from src.problem import tsp_check

def swap(route, i, j):
    neighbour = route.copy()
    neighbour[i] = route[j]
    neighbour[j] = route[i]
    return neighbour

def insert (route, i, j):
    neighbour = route.copy()
    loc = neighbour.pop(i)
    neighbour.insert(j, loc)
    return neighbour

def dva_opt(route, i, j):
    neighbour = route.copy()
    left = i
    right = j

    while left < right:
        neighbour[left] = route[right]
        neighbour[right] = route[left]
        left = left + 1
        right = right - 1

    return neighbour

def make_neighbour(route, operator, generator):
    #dve nasumicne pozicije bilo koje
    positions = generator.sample(range(1, len(route)-1), 2)
    i = min(positions)
    j = max(positions)

    if operator == 'swap':
        return swap(route, i, j)
    elif operator == 'insert':
        return insert(route, i, j)
    elif operator == 'dva_opt':
        return dva_opt(route, i, j)
    else:
        raise ValueError('Operator must be either \'swap\' or \'insert\'')


if __name__ == "__main__":
    route = [0, 1, 2, 3, 4, 5, 6, 0]
    generator = random.Random(42)
    all_valid = True

    print("Pocetna:", route)
    print("swap:   ", swap(route, 2, 5))
    print("insert: ", insert(route, 2, 5))
    print("2-opt:  ", dva_opt(route, 2, 5))

    for operator in ["swap", "insert", "dva_opt"]:
        for k in range(1000):
            neighbor = make_neighbour(route, operator, generator)
            if not tsp_check(neighbor, 7):
                all_valid = False
            if neighbor == route:
                all_valid = False

    print("Svi susedi validni:", all_valid)