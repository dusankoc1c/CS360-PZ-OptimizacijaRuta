import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from src.generator import generateMatrix, load_csv
from src.problem import napravi_matricu_rastojanja, duzina_rute, pocetna_ruta, tsp_check
from src.algoritmi import hill_climbing, simulated_annealing
from src.vizuelizacija import nacrtaj_rutu

st.set_page_config(page_title="Ruta dostavnog vozila", layout="wide")
st.title("Optimizacija rute dostavnog vozila")

st.sidebar.header("Lokacije")
source = st.sidebar.radio("Izvor lokacija", ["Generisanje", "CSV fajl"])
uploaded_file = None
num_locations = 30
map_seed = 42

if source == "Generisanje":
    num_locations = st.sidebar.slider("Broj lokacija (sa magacinom)", 5, 100, 30)
    map_seed = st.sidebar.number_input("Seed mape", min_value=0, value=42)
else:
    uploaded_file = st.sidebar.file_uploader("CSV sa kolonama x i y, prvi red je magacin", type="csv")

st.sidebar.header("Algoritam")
algorithm = st.sidebar.selectbox("Algoritam", ["Oba", "Hill Climbing", "Simulated Annealing"])
operator = st.sidebar.selectbox("Operator suseda", ["dva_opt", "insert", "swap"])
run_seed = st.sidebar.number_input("Seed pokretanja", min_value=0, value=1)

start_temperature = 100
cooling = 0.9995
if algorithm != "Hill Climbing":
    start_temperature = st.sidebar.slider("Pocetna temperatura", 10, 500, 100)
    cooling = st.sidebar.select_slider("Hladjenje", options=[0.99, 0.999, 0.9995, 0.9999], value=0.9995)

if not st.sidebar.button("Pokreni", type="primary"):
    st.info("Izaberi parametre levo i klikni Pokreni.")
    st.stop()

if source == "Generisanje":
    locations = generateMatrix(num_locations, map_seed)
else:
    if uploaded_file is None:
        st.error("Prvo ucitaj CSV fajl.")
        st.stop()
    try:
        locations = load_csv(uploaded_file)
    except ValueError as error:
        st.error(str(error))
        st.stop()
    if len(locations) < 4 or len(locations) > 100:
        st.error("Broj lokacija mora biti izmedju 4 i 100.")
        st.stop()

matrix = napravi_matricu_rastojanja(locations)
start_route = pocetna_ruta(len(locations), run_seed)
start_len = duzina_rute(start_route, matrix)

if start_len == 0:
    st.error("Sve lokacije su na istom mestu, pa nema sta da se optimizuje.")
    st.stop()

results = {}
with st.spinner("Trazim rutu..."):
    if algorithm == "Hill Climbing" or algorithm == "Oba":
        results["Hill Climbing"] = hill_climbing(start_route, matrix, operator, run_seed)
    if algorithm == "Simulated Annealing" or algorithm == "Oba":
        results["Simulated Annealing"] = simulated_annealing(
            start_route, matrix, operator, run_seed,
            start_temperature=start_temperature, cooling=cooling)

columns = st.columns(len(results) + 1)
figure, axis = plt.subplots(figsize=(6, 6))
nacrtaj_rutu(axis, locations, start_route, "Pocetna ruta: " + str(round(start_len, 1)))
columns[0].pyplot(figure)
plt.close(figure)

rows = []
column_index = 1
for name in results:
    result = results[name]
    figure, axis = plt.subplots(figsize=(6, 6))
    nacrtaj_rutu(axis, locations, result["route"], name + ": " + str(round(result["length"], 1)))
    columns[column_index].pyplot(figure)
    plt.close(figure)
    column_index += 1

    rows.append({
        "Algoritam": name,
        "Pocetna duzina": round(start_len, 1),
        "Konacna duzina": round(result["length"], 1),
        "Unapredjenje %": round((start_len - result["length"]) / start_len * 100, 1),
        "Vreme (s)": round(result["time"], 3),
        "Iteracija": result["iterations"],
        "Ispravna ruta": tsp_check(result["route"], len(locations))
    })

st.subheader("Poredjenje")
st.dataframe(pd.DataFrame(rows), hide_index=True)

st.subheader("Duzina rute kroz iteracije")
figure, axis = plt.subplots(figsize=(10, 4))
for name in results:
    axis.plot(results[name]["history"], label=name)
axis.set_xlabel("Iteracija")
axis.set_ylabel("Duzina trenutne rute")
axis.legend()
st.pyplot(figure)
plt.close(figure)