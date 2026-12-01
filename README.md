# Proyecto Final: Asignación de Visitas Colvatel S.A.S.

## Requisitos
Python 3.10+ y las librerías `pulp` y `pandas`.

## Instalación
Ejecute el siguiente comando en la raíz del proyecto:
`pip install -r requirements.txt`

## Ejecución
1. Para correr el modelo base y obtener la asignación óptima (equidad):
   `python src/modelo.py`
2. Para ejecutar el análisis de escenarios y validar factibilidad:
   `python src/escenarios.py`

## Estructura
- `data/`: Archivos CSV de visitas, técnicos y distancias.
- `src/`: Código fuente (`modelo.py`, `escenarios.py`, `verificar.py`).
- `output/`: Archivos generados con la asignación final.

## Hallazgos
Con 10 visitas y 5 técnicos, el modelo asigna todas las visitas.
La carga promedio es de 2.00 visitas por técnico.
El objetivo óptimo es 0.0 (equidad perfecta, tras eliminar el término constante de distancia).
