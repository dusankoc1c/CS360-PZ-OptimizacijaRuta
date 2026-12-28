# generisanje i ucitavanje lokacija tjst kordinata
import random
import pandas as pd
from anyio.streams import file

MAP_SIZE = 100
MAGACIN = (50.0, 50.0)

def generateMatrix(num_locations, seed):
    generator = random.Random(seed)
    locations = []
    i =0
    x = 0.0
    y = 0.0

    locations.append(MAGACIN)
    for i in range(1, num_locations):
        x = generator.uniform(0, MAP_SIZE)
        y = generator.uniform(0, MAP_SIZE)
        locations.append((x, y))

    return locations

#klasteri zato sto nisu sve lokacije ravnomerno rasporedjene
def generateClusters(broj_lokacija, broj_klastera, seed):
    """
    Pravi lokacije grupisane oko nekoliko centara ("kvartovi").
    Svaka lokacija se nalazi blizu jednog od centara klastera.
    """
    generator = random.Random(seed)
    lokacije = []
    centri = []
    i = 0
    centar = None
    x = 0.0
    y = 0.0
    rasipanje = 6.0

    for i in range(broj_klastera):
        x = generator.uniform(15, MAP_SIZE - 15)
        y = generator.uniform(15, MAP_SIZE - 15)
        centri.append((x, y))

    lokacije.append(MAGACIN)

    for i in range(1, broj_lokacija):
        centar = centri[i % broj_klastera]
        x = generator.gauss(centar[0], rasipanje)
        y = generator.gauss(centar[1], rasipanje)

        if x < 0:
            x = 0.0
        if x > MAP_SIZE:
            x = float(MAP_SIZE)
        if y < 0:
            y = 0.0
        if y > MAP_SIZE:
            y = float(MAP_SIZE)

        lokacije.append((x, y))

    return lokacije

def load_csv(file):
    #prvi red je magacin
    df = pd.read_csv(file)
    lokacije = []
    i = 0
    tabela = None

    try:
        tabela = pd.read_csv(file)
    except Exception:
        raise ValueError("Fajl nije moguce procitati kao CSV.")

    if "x" not in tabela.columns or "y" not in tabela.columns:
        raise ValueError("CSV mora imati kolone 'x' i 'y'.")

    if not pd.api.types.is_numeric_dtype(tabela["x"]) or not pd.api.types.is_numeric_dtype(tabela["y"]):
        raise ValueError("Kolone 'x' i 'y' moraju sadrzati samo brojeve.")
    if tabela["x"].isnull().any() or tabela["y"].isnull().any():
        raise ValueError("CSV sadrzi prazna polja.")

    if len(tabela) < 3:
        raise ValueError("Potrebne su najmanje 3 lokacije (magacin + 2 adrese).")

    for i in range(len(tabela)):
        lokacije.append((float(tabela["x"][i]), float(tabela["y"][i])))
    return lokacije

if __name__ == "__main__":
    prve = generateMatrix(5, 42)
    druge = generateMatrix(5, 42)
    trece = generateMatrix(5, 99)

    print("Nasumicne (seed 42):", prve)
    print("Isti seed daje iste tacke:", prve == druge)
    print("Drugi seed daje druge tacke:", prve != trece)
    print("Klasteri:", generateClusters(7, 2, 42))
