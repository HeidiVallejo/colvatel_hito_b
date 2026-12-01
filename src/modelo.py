import pulp
import pandas as pd
import contextlib
import io
import warnings
warnings.filterwarnings("ignore")

visitas = pd.read_csv('data/visitas_anonimizadas.csv').head(10)
tecnicos = pd.read_csv('data/tecnicos_anonimizados.csv').head(5)
J = list(visitas['id'])
I = list(tecnicos['id'])
franja = dict(zip(visitas['id'], visitas['franja']))
zona_v = dict(zip(visitas['id'], visitas['zona']))
zona_t = dict(zip(tecnicos['id'], tecnicos['zona']))
comp = {(i, j): (1 if zona_t[i] == zona_v[j] else 0) for i in I for j in J}

prob = pulp.LpProblem("Colvatel", pulp.LpMinimize)

x = {(i, j): prob.add_variable(f"x_{i}_{j}", cat="Binary") for i in I for j in J}
carga = {i: prob.add_variable(f"carga_{i}", lowBound=0, cat="Integer") for i in I}
d_plus = {i: prob.add_variable(f"d_plus_{i}", lowBound=0) for i in I}
d_minus = {i: prob.add_variable(f"d_minus_{i}", lowBound=0) for i in I}

# Meta cambiada a 2 (promedio real: 10 visitas / 5 tecnicos)
q = 2 
# Funcion objetivo: solo minimizar desviacion de carga (equidad)
prob += pulp.lpSum(d_plus[i] + d_minus[i] for i in I)

for j in J:
    prob += pulp.lpSum(x[(i, j)] for i in I) == 1

for i in I:
    prob += carga[i] == pulp.lpSum(x[(i, j)] for j in J)
    prob += carga[i] - q == d_plus[i] - d_minus[i]
    # Restricciones AM/PM
    prob += pulp.lpSum(x[(i, j)] for j in J if str(franja[j]).startswith('AM')) <= 3
    prob += pulp.lpSum(x[(i, j)] for j in J if str(franja[j]).startswith('PM')) <= 3

# Restricciones de compatibilidad (Zona)
for i in I:
    for j in J:
        prob += x[(i, j)] <= comp[(i, j)]

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    prob.solve()

print("=== MODELO BASE ===")
if pulp.value(prob.objective) is not None:
    print(f"Estado: Optimo | Objetivo (Desviación total): {pulp.value(prob.objective)}")
else:
    print("Estado: Infeasible (No factible)")
