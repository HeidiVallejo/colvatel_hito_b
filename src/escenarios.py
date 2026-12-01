import pulp
import pandas as pd
import contextlib
import io
import warnings
warnings.filterwarnings("ignore")

def resolver_modelo(q, cap_am, cap_pm, nombre):
    visitas = pd.read_csv('data/visitas_anonimizadas.csv').head(10)
    tecnicos = pd.read_csv('data/tecnicos_anonimizados.csv').head(5)
    J = list(visitas['id'])
    I = list(tecnicos['id'])
    franja = dict(zip(visitas['id'], visitas['franja']))
    zona_v = dict(zip(visitas['id'], visitas['zona']))
    zona_t = dict(zip(tecnicos['id'], tecnicos['zona']))
    comp = {(i, j): (1 if zona_t[i] == zona_v[j] else 0) for i in I for j in J}

    prob = pulp.LpProblem(f"Colvatel_{nombre}", pulp.LpMinimize)
    
    x = {(i, j): prob.add_variable(f"x_{i}_{j}", cat="Binary") for i in I for j in J}
    carga = {i: prob.add_variable(f"carga_{i}", lowBound=0, cat="Integer") for i in I}
    d_plus = {i: prob.add_variable(f"d_plus_{i}", lowBound=0) for i in I}
    d_minus = {i: prob.add_variable(f"d_minus_{i}", lowBound=0) for i in I}

    prob += pulp.lpSum(d_plus[i] + d_minus[i] for i in I)

    for j in J:
        prob += pulp.lpSum(x[(i, j)] for i in I) == 1

    for i in I:
        prob += carga[i] == pulp.lpSum(x[(i, j)] for j in J)
        prob += carga[i] - q == d_plus[i] - d_minus[i]
        prob += pulp.lpSum(x[(i, j)] for j in J if str(franja[j]).startswith('AM')) <= cap_am
        prob += pulp.lpSum(x[(i, j)] for j in J if str(franja[j]).startswith('PM')) <= cap_pm

    # AQUI AGREGAMOS LAS RESTRICCIONES DE COMPATIBILIDAD QUE FALTABAN
    for i in I:
        for j in J:
            prob += x[(i, j)] <= comp[(i, j)]

    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        prob.solve()
    
    # Verificamos el ESTADO correctamente (como pidió el profesor)
    status = pulp.LpStatus[prob.status]
    
    print(f"--- {nombre.replace('_', ' ')} ---")
    if status == 'Optimal':
        print(f"Estado: Óptimo | Objetivo: {pulp.value(prob.objective):.2f}")
        for i in I:
            print(f"  Técnico {i}: {int(pulp.value(carga[i]))} visitas")
    else:
        print(f"Estado: {status} (No factible)")
    print("\n")

print("=== ESCENARIOS CORREGIDOS HITO C / FINAL ===\n")
resolver_modelo(q=2, cap_am=3, cap_pm=3, nombre="Base_Equidad_q2")
resolver_modelo(q=2, cap_am=1, cap_pm=1, nombre="Restriccion_Capacidad_AM1_PM1")
resolver_modelo(q=5, cap_am=3, cap_pm=3, nombre="Meta_Original_q5")
resolver_modelo(q=3, cap_am=2, cap_pm=2, nombre="Escenario_Intermedio")
