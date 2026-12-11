# Compilador Integral Educativo

Compilador con interfaz gráfica hecho en Python como proyecto final de la materia de Compiladores (UNACH).

## Qué hace

- **Análisis léxico**: separa el código en tokens.
- **Análisis sintáctico**: revisa la estructura (por ejemplo, que `if`, `while`, `def` y `class` lleven dos puntos).
- **Análisis semántico**: detecta errores de significado en el código.
- **Árbol de expresiones**: lo construye, lo recorre (preorden, inorden, postorden) y lo dibuja.
- Incluye ejemplos listos para probar desde la interfaz.

## Tecnologías

Python · Tkinter / CustomTkinter

## Cómo correrlo

```bash
pip install customtkinter   # opcional: si no está, usa Tkinter normal
python compilador_gui.py
```
