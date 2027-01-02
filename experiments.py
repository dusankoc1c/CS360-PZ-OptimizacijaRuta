
import os
import statistics
import pandas as pd
import matplotlib.pyplot as plt
from src.generator import generateMatrix
from src.problem import napravi_matricu_rastojanja, duzina_rute, pocetna_ruta, tsp_check
from src.algoritmi import hill_climbing, simulated_annealing, brute_force

MAP_SEED = 42
NUM_RUNS = 20

def napravi_mapu(num_locations):
    return napravi_matricu_rastojanja(generateMatrix(num_locations, MAP_SEED))

def izmeri(algorithm, matrix, operator, cooling):
    #pokrece jedan alg NUM_RUNS puta i vraca jedan red tabele
    num_locations = len(matrix)
    start_lengths = []
    lengths = []
    improvments = []
    times  = []

    for seed in range(1, NUM_RUNS+1):
        start_route = pocetna_ruta(num_locations, seed)
        start_len = duzina_rute(start_route, matrix)

        if algorithm == "HC":
            result = hill_climbing(start_route, matrix, operator, seed)
        else:
            result = simulated_annealing(start_route, matrix, operator, seed, cooling=cooling)

        if not tsp_check(result["route"], num_locations):
            raise ValueError("Neispravna ruta")

        start_lengths.append(start_len)
        lengths.append(result["length"])
        improvments.append((start_len - result["length"]) / start_len * 100)
        times.append(result["time"])

    return {
        "Lokacija": num_locations,
        "Algoritam": algorithm,
        "Pocetna (prosek)": round(statistics.mean(start_lengths), 1),
        "Najbolja": round(min(lengths), 1),
        "Prosek": round(statistics.mean(lengths), 1),
        "Najgora": round(max(lengths), 1),
        "Std. devijacija": round(statistics.stdev(lengths), 1),
        "Unapredjenje %": round(statistics.mean(improvments), 1),
        "Vreme (s)": round(statistics.mean(times), 3)
    }

def sacuvaj_tabelu(rows, file_name):
    table = pd.DataFrame(rows)
    table.to_csv("results/" + file_name, index=False)
    print(table.to_string(index = False))
    print()

def eksperiment_velicina() :
    print("1 - HC i SA na tri velicine problema")
    rows = []
    for num_locations in [10, 30, 60]:
        matrix = napravi_mapu(num_locations)
        rows.append(izmeri("HC", matrix, "dva_opt", None))
        rows.append(izmeri("SA", matrix, "dva_opt", 0.9995))
    sacuvaj_tabelu(rows, "1_velicine.csv")

def eksperiment_operatori():
    print("2 - Poredjenje operatora suseda (HC, 30 lokacija)")
    rows = []
    matrix = napravi_mapu(30)
    for operator in ["swap", "insert", "dva_opt"]:
        row = izmeri("HC", matrix, operator, None)
        row["Operator"] = operator
        rows.append(row)
    sacuvaj_tabelu(rows, "2_operatori.csv")

def eksperiment_hladjenje() :
    print("3) Uticaj hladjenja na SA (60 lokacija)")
    rows = []
    matrix = napravi_mapu(60)
    for cooling in [0.99, 0.999, 0.9995, 0.9999]:
        row = izmeri("SA", matrix, "dva_opt", cooling)
        row["Hladjenje"] = cooling
        rows.append(row)
    sacuvaj_tabelu(rows, "3_hladjenje.csv")


def eksperiment_brute_force():
    print("4) Brute force: vreme raste sa brojem lokacija")
    rows = []
    sizes = []
    times = []
    for num_locations in [7, 8, 9, 10, 11]:
        result = brute_force(napravi_mapu(num_locations))
        sizes.append(num_locations)
        times.append(result["time"])
        rows.append({
            "Lokacija": num_locations,
            "Broj ruta": result["iterations"],
            "Optimum": round(result["length"], 1),
            "Vreme (s)": round(result["time"], 4)
        })
    sacuvaj_tabelu(rows, "4_brute_force.csv")

    # Log skala: svaki podeok je 10 puta veci, inace se mala vremena ne bi videla
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.plot(sizes, times, "o-", color="firebrick")
    axis.set_yscale("log")
    axis.set_xticks(sizes)
    axis.set_xlabel("Broj lokacija")
    axis.set_ylabel("Vreme u sekundama (log skala)")
    axis.set_title("Brute force: eksplozija vremena")
    figure.savefig("results/brute_force_vreme.png", dpi=150)
    plt.close(figure)

def grafikon_konvergencije():
    # Kako se duzina menja kroz iteracije, za jedno pokretanje
    matrix = napravi_mapu(30)
    start_route = pocetna_ruta(30, 1)
    hc = hill_climbing(start_route, matrix, "dva_opt", 1)
    sa = simulated_annealing(start_route, matrix, "dva_opt", 1)

    figure, axis = plt.subplots(figsize=(9, 5))
    axis.plot(sa["history"], color="darkorange", label="Simulated Annealing")
    axis.plot(hc["history"], color="steelblue", label="Hill Climbing")
    axis.set_xlabel("Iteracija")
    axis.set_ylabel("Duzina trenutne rute")
    axis.set_title("Konvergencija, 30 lokacija")
    axis.legend()
    figure.savefig("results/konvergencija.png", dpi=150)
    plt.close(figure)


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    eksperiment_velicina()
    eksperiment_operatori()
    eksperiment_hladjenje()
    eksperiment_brute_force()
    grafikon_konvergencije()
    print("Gotovo, rezultati su u folderu results/")
