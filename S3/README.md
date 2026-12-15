# Sumativa 3 — Modelamiento Predictivo Integrado | Grupo 8
**Estado histórico:** actividades 4–6 ejecutadas. Para la versión integrada consultar [README_CIERRE.md](README_CIERRE.md). Revisión técnica asistida por IA. Se preserva la línea base S1/S2.

- [Matriz de cumplimiento](plan/MATRIZ_CUMPLIMIENTO.md) y [protocolo](plan/protocolo_modelamiento.json).
- [Partición congelada](resultados/particion_manifest.json): 70/30 agrupada y estratificada, cinco folds agrupados en train. No hay ID de usuario; grupos por firma de predictores completos admisibles.
- [Formativa 2](../Formativa2/Formativa2_Modelamiento.ipynb): Logit con tres predictores originales, mediana train; umbral 0,5 y sensibilidad por F1 OOF train. No usar test para ajuste.
- [Notebook maestro](Sumativa3_Modelamiento_Maestro.ipynb): OLS para duración y rebote, diagnóstico, error OOF y test con respaldo MCAR únicamente para evaluación, 2.960 predicciones de celdas ocultas. No se elige todavía la estrategia final.
- [Control técnico](../revision_equipo/CONTROL_ETAPAS4_6.md).

## Reproducción (Python 3.13.5)
Desde raíz, con la copia completa del repositorio:
```
python -m pip install -r S3/requirements_preparacion.txt
python -m ipykernel install --user --name python3
python S3/src/validar_preparacion.py
python S3/src/validar_etapas4_6.py
```
El segundo control comprueba resultados y reejecuta en copia temporal, sin alterar entregables. `python S3/src/datos_modelamiento.py` reconstruye la partición; su huella debe coincidir con el manifiesto.

Pendientes en este avance histórico: comparación de tres estrategias, tres modelos logísticos, diagnósticos y bootstrap final, informe 10 páginas y presentación 10 minutos. Fecha S3 y rúbrica por niveles pendientes de confirmar. No se atribuye el trabajo automatizado a aportes personales ni se afirma entrega académica.
