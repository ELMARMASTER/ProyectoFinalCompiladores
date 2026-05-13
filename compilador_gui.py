"""
=============================================================================
  COMPILADOR INTEGRAL EDUCATIVO - Herramienta de Análisis de Lenguajes
  Desarrollado con customtkinter y POO
  Módulos: Léxico, Sintáctico, Árbol de Expresiones, Recorridos
=============================================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
import re
import math

# ─── Intentar importar customtkinter, si no está, usar tkinter con estilos ───
try:
    import customtkinter as ctk
    CTK_DISPONIBLE = True
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
except ImportError:
    CTK_DISPONIBLE = False

# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 1: NODO DEL ÁRBOL BINARIO DE EXPRESIONES
# ══════════════════════════════════════════════════════════════════════════════

class NodoArbol:
    """Representa un nodo en el árbol binario de expresiones."""

    def __init__(self, valor):
        self.valor = valor          # Valor del nodo (operador u operando)
        self.izquierdo = None       # Hijo izquierdo
        self.derecho = None         # Hijo derecho

    def es_hoja(self):
        """Retorna True si el nodo no tiene hijos."""
        return self.izquierdo is None and self.derecho is None


# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 2: ANALIZADOR LÉXICO
# ══════════════════════════════════════════════════════════════════════════════

class AnalizadorLexico:
    """
    Realiza el análisis léxico de una cadena de entrada.
    Identifica tokens: palabras reservadas, identificadores,
    números, operadores, símbolos, cadenas y comentarios.
    Incluye detección de operadores lógicos, asignación compuesta,
    y reporte de tokens desconocidos.
    """

    # Palabras reservadas del lenguaje
    PALABRAS_RESERVADAS = {
        'if', 'else', 'elif', 'while', 'for', 'do', 'return',
        'print', 'input', 'def', 'class', 'import', 'from',
        'True', 'False', 'None', 'and', 'or', 'not', 'in',
        'break', 'continue', 'pass', 'try', 'except', 'finally',
        'with', 'as', 'lambda', 'yield', 'global', 'nonlocal',
        'is', 'del', 'raise', 'assert',
    }

    # Operadores lógicos (sub-conjunto de palabras reservadas)
    OPERADORES_LOGICOS = {'and', 'or', 'not', 'in', 'is'}

    # Patrones de tokens ordenados por prioridad
    PATRONES_TOKEN = [
        ('COMENTARIO',    r'#[^\n]*'),
        ('CADENA',        r'\"\"\"[\s\S]*?\"\"\"|\'\'\'[\s\S]*?\'\'\'|"[^"]*"|\x27[^\x27]*\x27'),
        ('FLOTANTE',      r'\d+\.\d+'),
        ('ENTERO',        r'\d+'),
        ('OPERADOR_ASIG_C', r'\+=|-=|\*=|/=|%=|\*\*=|//='),
        ('OPERADOR_REL',  r'==|!=|<=|>=|<|>'),
        ('OPERADOR_ASIG', r'='),
        ('OPERADOR_ARIT', r'\*\*|//|[+\-*/^%]'),
        ('PARENTESIS_A',  r'\('),
        ('PARENTESIS_C',  r'\)'),
        ('CORCHETE_A',    r'\['),
        ('CORCHETE_C',    r'\]'),
        ('LLAVE_A',       r'\{'),
        ('LLAVE_C',       r'\}'),
        ('COMA',          r','),
        ('PUNTO_COMA',    r';'),
        ('DOS_PUNTOS',    r':'),
        ('PUNTO',         r'\.'),
        ('IDENTIFICADOR', r'[A-Za-z_][A-Za-z0-9_]*'),
        ('ESPACIO',       r'\s+'),
        ('DESCONOCIDO',   r'.'),
    ]

    def __init__(self):
        # Compilar el patrón maestro con grupos nombrados
        self.patron_maestro = re.compile(
            '|'.join(f'(?P<{nombre}>{patron})'
                     for nombre, patron in self.PATRONES_TOKEN)
        )
        self.errores_lexicos = []

    def analizar(self, codigo):
        """
        Analiza el código fuente y retorna una lista de tokens.
        Cada token es un dict con: tipo, lexema, linea, columna.
        """
        tokens = []
        self.errores_lexicos = []
        linea_actual = 1
        inicio_linea = 0

        for match in self.patron_maestro.finditer(codigo):
            tipo = match.lastgroup
            lexema = match.group()
            columna = match.start() - inicio_linea + 1

            # Contar saltos de línea
            if tipo == 'ESPACIO':
                saltos = lexema.count('\n')
                if saltos > 0:
                    linea_actual += saltos
                    inicio_linea = match.end() - len(lexema.split('\n')[-1])
                continue  # Ignorar espacios en los tokens

            # Ignorar comentarios como tokens, pero registrarlos
            if tipo == 'COMENTARIO':
                tokens.append({
                    'tipo': tipo,
                    'lexema': lexema,
                    'linea': linea_actual,
                    'columna': columna,
                })
                continue

            # Reclasificar identificadores como palabras reservadas u operadores lógicos
            if tipo == 'IDENTIFICADOR' and lexema in self.PALABRAS_RESERVADAS:
                if lexema in self.OPERADORES_LOGICOS:
                    tipo = 'OPERADOR_LOG'
                else:
                    tipo = 'RESERVADA'

            # Reportar tokens desconocidos
            if tipo == 'DESCONOCIDO':
                self.errores_lexicos.append({
                    'lexema': lexema,
                    'linea': linea_actual,
                    'columna': columna,
                })

            tokens.append({
                'tipo': tipo,
                'lexema': lexema,
                'linea': linea_actual,
                'columna': columna
            })

        return tokens

    def detectar_contexto(self, codigo):
        """
        Detecta si la entrada es código de programación o expresión matemática.
        Retorna: 'codigo', 'expresion', o 'mixto'
        """
        tokens = self.analizar(codigo)
        tiene_reservada = any(t['tipo'] == 'RESERVADA' for t in tokens)
        tiene_operadores = any(t['tipo'] == 'OPERADOR_ARIT' for t in tokens)
        tiene_asignacion = any(t['tipo'] in ('OPERADOR_ASIG', 'OPERADOR_ASIG_C')
                               for t in tokens)

        if tiene_reservada or tiene_asignacion:
            return 'codigo'
        elif tiene_operadores:
            return 'expresion'
        else:
            return 'mixto'


# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 3: ANALIZADOR SINTÁCTICO
# ══════════════════════════════════════════════════════════════════════════════

class AnalizadorSintactico:
    """
    Realiza el análisis sintáctico completo:
    - Valida balanceo de paréntesis, corchetes y llaves.
    - Verifica estructuras de control (if, while, for, def, class).
    - Detecta operadores consecutivos inválidos.
    - Detecta paréntesis vacíos.
    - Verifica dos puntos después de estructuras de control.
    - Valida else/elif sin if precedente.
    - Detecta return fuera de función y break/continue fuera de bucle.
    - Verifica operadores al inicio/final de expresión.
    - Detecta asignaciones en contextos inesperados.
    """

    def __init__(self):
        self.errores = []
        self.advertencias = []
        self.log = []

    def analizar(self, tokens, codigo_original):
        """
        Recibe la lista de tokens y el código original.
        Retorna (es_valido, lista_de_mensajes)
        """
        self.errores = []
        self.advertencias = []
        self.log = []

        # Filtrar comentarios para el análisis
        tokens_filtrados = [t for t in tokens if t['tipo'] != 'COMENTARIO']

        self._validar_balanceo(tokens_filtrados)
        self._validar_estructuras_control(tokens_filtrados)
        self._validar_operadores_consecutivos(tokens_filtrados)
        self._validar_expresiones_vacias(tokens_filtrados)
        self._validar_dos_puntos(tokens_filtrados)
        self._validar_else_elif(tokens_filtrados)
        self._validar_return_break_continue(tokens_filtrados)
        self._validar_operador_inicio_fin(tokens_filtrados)
        self._validar_tokens_desconocidos(tokens)

        if not self.errores:
            self.log.append("✅ ANÁLISIS SINTÁCTICO: La estructura es VÁLIDA.")
        else:
            self.log.append(f"❌ ANÁLISIS SINTÁCTICO: Se encontraron {len(self.errores)} error(es).")

        return len(self.errores) == 0, self.log + self.errores + self.advertencias

    def _validar_balanceo(self, tokens):
        """Valida que todos los delimitadores estén correctamente balanceados."""
        pila = []
        pares = {')': '(', ']': '[', '}': '{'}

        self.log.append("─── Validación de Balanceo de Delimitadores ───")

        for token in tokens:
            lexema = token['lexema']
            if lexema in '([{':
                pila.append((lexema, token['linea'], token['columna']))
                self.log.append(
                    f"  └─ Apertura '{lexema}' en línea {token['linea']}, col {token['columna']}")
            elif lexema in ')]}':
                if not pila:
                    self.errores.append(
                        f"❌ Error en línea {token['linea']}, col {token['columna']}: "
                        f"'{lexema}' sin delimitador de apertura.")
                elif pila[-1][0] != pares[lexema]:
                    esperado = {v: k for k, v in pares.items()}[pila[-1][0]]
                    self.errores.append(
                        f"❌ Error en línea {token['linea']}, col {token['columna']}: "
                        f"Se esperaba '{esperado}' pero se encontró '{lexema}'.")
                    pila.pop()
                else:
                    apertura = pila.pop()
                    self.log.append(
                        f"  └─ Par correcto: '{apertura[0]}' (L{apertura[1]}) ↔ "
                        f"'{lexema}' (L{token['linea']})")

        for simbolo, linea, col in pila:
            self.errores.append(
                f"❌ Error: '{simbolo}' en línea {linea}, col {col} nunca fue cerrado.")

        if not self.errores:
            self.log.append("  ✅ Todos los delimitadores están correctamente balanceados.")

    def _validar_estructuras_control(self, tokens):
        """Verifica uso correcto básico de estructuras de control."""
        self.log.append("─── Validación de Estructuras de Control ───")
        lexemas = [t['lexema'] for t in tokens]

        for i, token in enumerate(tokens):
            if token['lexema'] in ('if', 'while', 'for'):
                if i + 1 < len(lexemas) and lexemas[i + 1] != '(':
                    self.advertencias.append(
                        f"⚠️  Advertencia: '{token['lexema']}' en línea {token['linea']} "
                        f"sin paréntesis explícitos (válido en Python).")

        estructuras = [t for t in tokens
                       if t['lexema'] in ('if', 'while', 'for', 'def', 'class')]
        if not estructuras:
            self.log.append("  ℹ️  No se detectaron estructuras de control en la entrada.")
        else:
            for est in estructuras:
                self.log.append(
                    f"  └─ '{est['lexema']}' detectado en línea {est['linea']}")
            self.log.append(
                f"  ✅ {len(estructuras)} estructura(s) de control detectada(s) y revisada(s).")

    def _validar_operadores_consecutivos(self, tokens):
        """Detecta operadores aritméticos consecutivos."""
        self.log.append("─── Validación de Operadores ───")
        encontro_error = False

        for i in range(len(tokens) - 1):
            actual = tokens[i]
            siguiente = tokens[i + 1]
            if (actual['tipo'] == 'OPERADOR_ARIT' and
                    siguiente['tipo'] == 'OPERADOR_ARIT' and
                    actual['lexema'] != '-' and siguiente['lexema'] != '-'):
                self.errores.append(
                    f"❌ Error en línea {actual['linea']}: Operadores consecutivos "
                    f"'{actual['lexema']}' y '{siguiente['lexema']}'.")
                encontro_error = True

        if not encontro_error:
            self.log.append("  ✅ No se encontraron operadores consecutivos inválidos.")

    def _validar_expresiones_vacias(self, tokens):
        """Detecta paréntesis, corchetes o llaves vacíos innecesarios."""
        self.log.append("─── Validación de Expresiones Vacías ───")
        encontro = False
        pares_vacios = [
            ('PARENTESIS_A', 'PARENTESIS_C', '()'),
            ('CORCHETE_A', 'CORCHETE_C', '[]'),
            ('LLAVE_A', 'LLAVE_C', '{}'),
        ]
        for i in range(len(tokens) - 1):
            for tipo_a, tipo_c, nombre in pares_vacios:
                if tokens[i]['tipo'] == tipo_a and tokens[i + 1]['tipo'] == tipo_c:
                    # () después de un identificador (llamada) o [] (lista) no es error
                    es_llamada = (i > 0 and tokens[i - 1]['tipo'] == 'IDENTIFICADOR'
                                  and nombre == '()')
                    if not es_llamada:
                        self.advertencias.append(
                            f"⚠️  Advertencia: '{nombre}' vacíos en línea "
                            f"{tokens[i]['linea']}.")
                        encontro = True
        if not encontro:
            self.log.append("  ✅ No se encontraron expresiones vacías.")

    def _validar_dos_puntos(self, tokens):
        """Verifica que if, elif, else, while, for, def, class tengan dos puntos."""
        self.log.append("─── Validación de Dos Puntos en Estructuras ───")
        requiere_dos_puntos = {'if', 'elif', 'else', 'while', 'for', 'def', 'class',
                               'try', 'except', 'finally', 'with'}
        encontro_error = False

        for i, token in enumerate(tokens):
            if token['tipo'] == 'RESERVADA' and token['lexema'] in requiere_dos_puntos:
                linea_struct = token['linea']
                # Buscar ':' en la misma línea o antes de la siguiente estructura
                tiene_dos_puntos = False
                j = i + 1
                while j < len(tokens):
                    if tokens[j]['linea'] > linea_struct:
                        break
                    if tokens[j]['tipo'] == 'DOS_PUNTOS':
                        tiene_dos_puntos = True
                        break
                    j += 1
                if not tiene_dos_puntos:
                    self.errores.append(
                        f"❌ Error en línea {linea_struct}: "
                        f"Falta ':' después de '{token['lexema']}'.")
                    encontro_error = True

        if not encontro_error:
            self.log.append("  ✅ Todas las estructuras tienen ':' correctamente.")

    def _validar_else_elif(self, tokens):
        """Verifica que else/elif tengan un if previo."""
        self.log.append("─── Validación de else/elif ───")
        encontro_error = False
        tiene_if = False

        for token in tokens:
            if token['lexema'] == 'if':
                tiene_if = True
            elif token['lexema'] in ('else', 'elif'):
                if not tiene_if:
                    self.errores.append(
                        f"❌ Error en línea {token['linea']}: "
                        f"'{token['lexema']}' sin 'if' previo.")
                    encontro_error = True

        if not encontro_error:
            self.log.append("  ✅ Estructura if/elif/else correcta.")

    def _validar_return_break_continue(self, tokens):
        """Verifica que return esté dentro de función y break/continue en bucle."""
        self.log.append("─── Validación de return/break/continue ───")
        encontro_error = False
        profundidad_func = 0
        profundidad_bucle = 0

        for token in tokens:
            if token['lexema'] == 'def':
                profundidad_func += 1
            elif token['lexema'] in ('while', 'for'):
                profundidad_bucle += 1
            elif token['lexema'] == 'return':
                if profundidad_func == 0:
                    self.advertencias.append(
                        f"⚠️  Advertencia en línea {token['linea']}: "
                        f"'return' posiblemente fuera de función.")
                    encontro_error = True
            elif token['lexema'] in ('break', 'continue'):
                if profundidad_bucle == 0:
                    self.errores.append(
                        f"❌ Error en línea {token['linea']}: "
                        f"'{token['lexema']}' fuera de un bucle.")
                    encontro_error = True

        if not encontro_error:
            self.log.append("  ✅ return/break/continue en contexto válido.")

    def _validar_operador_inicio_fin(self, tokens):
        """Detecta operadores al inicio o final de una expresión."""
        self.log.append("─── Validación de Operadores en Posición Inválida ───")
        encontro = False
        # Filtrar tokens relevantes (no comentarios ni desconocidos)
        relevantes = [t for t in tokens
                      if t['tipo'] not in ('COMENTARIO', 'DESCONOCIDO')]
        if relevantes:
            primero = relevantes[0]
            if primero['tipo'] == 'OPERADOR_ARIT' and primero['lexema'] not in ('+', '-'):
                self.errores.append(
                    f"❌ Error en línea {primero['linea']}: "
                    f"Operador '{primero['lexema']}' al inicio de la expresión.")
                encontro = True
            ultimo = relevantes[-1]
            if ultimo['tipo'] == 'OPERADOR_ARIT':
                self.errores.append(
                    f"❌ Error en línea {ultimo['linea']}: "
                    f"Operador '{ultimo['lexema']}' al final de la expresión.")
                encontro = True
        if not encontro:
            self.log.append("  ✅ No se encontraron operadores en posición inválida.")

    def _validar_tokens_desconocidos(self, tokens):
        """Reporta tokens desconocidos encontrados por el léxico."""
        self.log.append("─── Tokens No Reconocidos ───")
        desconocidos = [t for t in tokens if t['tipo'] == 'DESCONOCIDO']
        if desconocidos:
            for t in desconocidos:
                self.errores.append(
                    f"❌ Error en línea {t['linea']}, col {t['columna']}: "
                    f"Token no reconocido '{t['lexema']}'.")
        else:
            self.log.append("  ✅ Todos los tokens fueron reconocidos correctamente.")


# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 3.5: ANALIZADOR SEMÁNTICO (Mejorado)
# ══════════════════════════════════════════════════════════════════════════════

class AnalizadorSemantico:
    """
    Realiza el análisis semántico completo sobre la lista de tokens:
    - Construye una tabla de símbolos con ámbitos.
    - Detecta variables usadas sin declarar.
    - Detecta variables declaradas pero nunca usadas.
    - Detecta posible división por cero.
    - Verifica compatibilidad de tipos en asignaciones y operaciones.
    - Valida llamadas a funciones definidas con 'def'.
    - Detecta declaraciones duplicadas en el mismo ámbito.
    - Verifica asignaciones compuestas (+=, -=, etc.).
    - Valida tipos en condiciones (if/while).
    - Detecta clases e imports.
    - Genera resumen estadístico del análisis.
    """

    BUILTIN = {
        'print', 'input', 'len', 'range', 'int', 'float', 'str',
        'list', 'dict', 'set', 'tuple', 'type', 'True', 'False',
        'None', 'abs', 'max', 'min', 'sum', 'open', 'enumerate',
        'zip', 'map', 'filter', 'sorted', 'reversed', 'bool',
        'round', 'isinstance', 'issubclass', 'hasattr', 'getattr',
        'setattr', 'super', 'property', 'staticmethod', 'classmethod',
        'object', 'Exception', 'ValueError', 'TypeError', 'KeyError',
        'IndexError', 'AttributeError', 'RuntimeError', 'StopIteration',
    }

    def __init__(self):
        self.errores = []
        self.advertencias = []
        self.log = []
        self.tabla_simbolos = {}

    # ------------------------------------------------------------------
    def analizar(self, tokens, codigo_original):
        """
        Punto de entrada. Recibe tokens y código original.
        Retorna (es_valido, mensajes, tabla_simbolos).
        """
        self.errores = []
        self.advertencias = []
        self.log = []
        self.tabla_simbolos = {}

        # Filtrar comentarios
        tokens_f = [t for t in tokens if t['tipo'] != 'COMENTARIO']

        self.log.append("═══ ANÁLISIS SEMÁNTICO ═══")

        self._construir_tabla_simbolos(tokens_f)
        self._verificar_uso_variables(tokens_f)
        self._verificar_division_por_cero(tokens_f)
        self._verificar_tipos_asignacion(tokens_f)
        self._verificar_funciones(tokens_f)
        self._verificar_variables_no_usadas()
        self._verificar_duplicados(tokens_f)
        self._verificar_asignacion_compuesta(tokens_f)
        self._verificar_condiciones(tokens_f)
        self._verificar_clases(tokens_f)
        self._verificar_imports(tokens_f)
        self._generar_resumen(tokens_f)

        if not self.errores:
            self.log.append("✅ ANÁLISIS SEMÁNTICO: No se encontraron errores semánticos.")
        else:
            self.log.append(
                f"❌ ANÁLISIS SEMÁNTICO: Se encontraron {len(self.errores)} error(es).")

        mensajes = self.log + self.errores + self.advertencias
        return len(self.errores) == 0, mensajes, self.tabla_simbolos

    # ------------------------------------------------------------------
    def _construir_tabla_simbolos(self, tokens):
        """Recorre los tokens buscando asignaciones y definiciones."""
        self.log.append("─── Construcción de Tabla de Símbolos ───")
        i = 0
        while i < len(tokens):
            tok = tokens[i]

            # --- declaración de función: def nombre(...)
            if tok['tipo'] == 'RESERVADA' and tok['lexema'] == 'def':
                if i + 1 < len(tokens) and tokens[i + 1]['tipo'] == 'IDENTIFICADOR':
                    nombre = tokens[i + 1]['lexema']
                    # contar parámetros
                    params = self._extraer_parametros(tokens, i + 2)
                    self.tabla_simbolos[nombre] = {
                        'tipo': 'función',
                        'linea_decl': tok['linea'],
                        'usada': False,
                        'valor': None,
                        'params': params,
                    }
                    self.log.append(
                        f"  └─ Función '{nombre}' declarada en línea {tok['linea']}"
                        f" con {len(params)} parámetro(s): {params}")
                    # registrar parámetros como variables locales
                    for p in params:
                        self.tabla_simbolos[p] = {
                            'tipo': 'parámetro',
                            'linea_decl': tok['linea'],
                            'usada': False,
                            'valor': None,
                        }

            # --- asignación simple:  identificador = expresión
            if (tok['tipo'] == 'IDENTIFICADOR'
                    and i + 1 < len(tokens)
                    and tokens[i + 1]['tipo'] == 'OPERADOR_ASIG'):
                nombre = tok['lexema']
                tipo_valor = self._inferir_tipo_valor(tokens, i + 2)
                if nombre not in self.tabla_simbolos:
                    self.tabla_simbolos[nombre] = {
                        'tipo': tipo_valor,
                        'linea_decl': tok['linea'],
                        'usada': False,
                        'valor': self._extraer_valor(tokens, i + 2),
                    }
                    self.log.append(
                        f"  └─ Variable '{nombre}' declarada en línea"
                        f" {tok['linea']} (tipo inferido: {tipo_valor})")
                else:
                    # reasignación
                    self.tabla_simbolos[nombre]['tipo'] = tipo_valor
                    self.tabla_simbolos[nombre]['valor'] = self._extraer_valor(
                        tokens, i + 2)
                    self.log.append(
                        f"  └─ Variable '{nombre}' reasignada en línea"
                        f" {tok['linea']} (tipo: {tipo_valor})")
            i += 1

        if not self.tabla_simbolos:
            self.log.append("  ℹ️  No se detectaron declaraciones de variables ni funciones.")

    # ------------------------------------------------------------------
    def _verificar_uso_variables(self, tokens):
        """Detecta identificadores usados sin declaración previa."""
        self.log.append("─── Verificación de Variables ───")
        builtin = {
            'print', 'input', 'len', 'range', 'int', 'float', 'str',
            'list', 'dict', 'set', 'tuple', 'type', 'True', 'False',
            'None', 'abs', 'max', 'min', 'sum', 'open', 'enumerate',
            'zip', 'map', 'filter', 'sorted', 'reversed',
        }
        declaradas_hasta = {}  # nombre -> primera línea de declaración

        # primera pasada: líneas de declaración
        for i, tok in enumerate(tokens):
            if (tok['tipo'] == 'IDENTIFICADOR'
                    and i + 1 < len(tokens)
                    and tokens[i + 1]['tipo'] == 'OPERADOR_ASIG'):
                nombre = tok['lexema']
                if nombre not in declaradas_hasta:
                    declaradas_hasta[nombre] = tok['linea']
            if tok['tipo'] == 'RESERVADA' and tok['lexema'] == 'def':
                if i + 1 < len(tokens):
                    declaradas_hasta[tokens[i + 1]['lexema']] = tok['linea']
                    params = self._extraer_parametros(tokens, i + 2)
                    for p in params:
                        if p not in declaradas_hasta:
                            declaradas_hasta[p] = tok['linea']
            # for variable
            if tok['tipo'] == 'RESERVADA' and tok['lexema'] == 'for':
                if i + 1 < len(tokens) and tokens[i + 1]['tipo'] == 'IDENTIFICADOR':
                    nombre = tokens[i + 1]['lexema']
                    if nombre not in declaradas_hasta:
                        declaradas_hasta[nombre] = tok['linea']
                        if nombre not in self.tabla_simbolos:
                            self.tabla_simbolos[nombre] = {
                                'tipo': 'iterador',
                                'linea_decl': tok['linea'],
                                'usada': False,
                                'valor': None,
                            }

        # segunda pasada: detectar usos sin declaración
        no_declaradas_reportadas = set()
        encontro_error = False
        for i, tok in enumerate(tokens):
            if tok['tipo'] != 'IDENTIFICADOR':
                continue
            nombre = tok['lexema']
            if nombre in builtin:
                continue
            # si es la parte izq de una asignación, omitir
            if i + 1 < len(tokens) and tokens[i + 1]['tipo'] == 'OPERADOR_ASIG':
                continue
            # si viene después de 'def', es nombre de función
            if i > 0 and tokens[i - 1]['lexema'] == 'def':
                continue
            # verificar si fue declarada antes de esta línea
            if nombre not in declaradas_hasta:
                if nombre not in no_declaradas_reportadas:
                    self.errores.append(
                        f"❌ Error semántico en línea {tok['linea']}: "
                        f"Variable '{nombre}' usada sin declaración previa.")
                    no_declaradas_reportadas.add(nombre)
                    encontro_error = True
            else:
                # marcar como usada
                if nombre in self.tabla_simbolos:
                    self.tabla_simbolos[nombre]['usada'] = True

        if not encontro_error:
            self.log.append("  ✅ Todas las variables utilizadas están declaradas.")

    # ------------------------------------------------------------------
    def _verificar_division_por_cero(self, tokens):
        """Detecta divisiones donde el divisor es literalmente 0."""
        self.log.append("─── Verificación de División por Cero ───")
        encontro = False
        for i in range(len(tokens) - 1):
            if (tokens[i]['tipo'] == 'OPERADOR_ARIT'
                    and tokens[i]['lexema'] == '/'
                    and i + 1 < len(tokens)
                    and tokens[i + 1]['tipo'] == 'ENTERO'
                    and tokens[i + 1]['lexema'] == '0'):
                self.errores.append(
                    f"❌ Error semántico en línea {tokens[i]['linea']}: "
                    f"División por cero detectada.")
                encontro = True
        if not encontro:
            self.log.append("  ✅ No se detectaron divisiones por cero.")

    # ------------------------------------------------------------------
    def _verificar_tipos_asignacion(self, tokens):
        """Verifica compatibilidad básica de tipos en operaciones."""
        self.log.append("─── Verificación de Tipos ───")
        encontro = False
        for i in range(len(tokens)):
            tok = tokens[i]
            if tok['tipo'] != 'OPERADOR_ARIT':
                continue
            # operandos inmediatos
            izq = tokens[i - 1] if i > 0 else None
            der = tokens[i + 1] if i + 1 < len(tokens) else None
            if izq and der:
                tipo_izq = self._tipo_token(izq)
                tipo_der = self._tipo_token(der)
                if (tipo_izq and tipo_der
                        and tipo_izq != tipo_der
                        and 'cadena' in (tipo_izq, tipo_der)
                        and tok['lexema'] not in ('+', '*')):
                    self.advertencias.append(
                        f"⚠️  Advertencia en línea {tok['linea']}: "
                        f"Operación '{tok['lexema']}' entre {tipo_izq} "
                        f"y {tipo_der} puede causar error de tipos.")
                    encontro = True
        if not encontro:
            self.log.append("  ✅ No se detectaron incompatibilidades de tipos.")

    # ------------------------------------------------------------------
    def _verificar_funciones(self, tokens):
        """Verifica que las funciones llamadas estén definidas."""
        self.log.append("─── Verificación de Funciones ───")
        builtin = {
            'print', 'input', 'len', 'range', 'int', 'float', 'str',
            'list', 'dict', 'set', 'tuple', 'type', 'abs', 'max',
            'min', 'sum', 'open', 'enumerate', 'zip', 'map', 'filter',
            'sorted', 'reversed',
        }
        funciones_def = {
            n for n, info in self.tabla_simbolos.items()
            if info['tipo'] == 'función'
        }
        encontro = False
        for i in range(len(tokens) - 1):
            tok = tokens[i]
            sig = tokens[i + 1]
            if (tok['tipo'] == 'IDENTIFICADOR'
                    and sig['tipo'] == 'PARENTESIS_A'
                    and tok['lexema'] not in builtin
                    and tok['lexema'] not in funciones_def):
                # check not preceded by 'def'
                if i > 0 and tokens[i - 1]['lexema'] == 'def':
                    continue
                self.advertencias.append(
                    f"⚠️  Advertencia en línea {tok['linea']}: "
                    f"Función '{tok['lexema']}()' llamada pero no definida "
                    f"en el código analizado.")
                encontro = True
            # marcar función como usada
            if tok['lexema'] in funciones_def and sig['tipo'] == 'PARENTESIS_A':
                if i > 0 and tokens[i - 1]['lexema'] == 'def':
                    continue
                self.tabla_simbolos[tok['lexema']]['usada'] = True
        if not encontro:
            self.log.append("  ✅ Todas las funciones llamadas están definidas o son built-in.")

    # ------------------------------------------------------------------
    def _verificar_variables_no_usadas(self):
        """Reporta variables declaradas pero nunca usadas."""
        self.log.append("─── Variables Declaradas No Usadas ───")
        encontro = False
        for nombre, info in self.tabla_simbolos.items():
            if not info['usada'] and info['tipo'] not in ('función', 'parámetro', 'clase', 'módulo'):
                self.advertencias.append(
                    f"⚠️  Advertencia: Variable '{nombre}' declarada en "
                    f"línea {info['linea_decl']} pero nunca usada.")
                encontro = True
        if not encontro:
            self.log.append("  ✅ Todas las variables declaradas son utilizadas.")

    # ------------------------------------------------------------------
    def _verificar_duplicados(self, tokens):
        """Detecta declaraciones duplicadas de funciones o variables reasignadas sin uso."""
        self.log.append("─── Verificación de Declaraciones Duplicadas ───")
        encontro = False
        vistas = {}  # nombre -> [lineas]
        for i, tok in enumerate(tokens):
            if tok['tipo'] == 'RESERVADA' and tok['lexema'] == 'def':
                if i + 1 < len(tokens) and tokens[i+1]['tipo'] == 'IDENTIFICADOR':
                    nombre = tokens[i+1]['lexema']
                    if nombre not in vistas:
                        vistas[nombre] = []
                    vistas[nombre].append(tok['linea'])
        for nombre, lineas in vistas.items():
            if len(lineas) > 1:
                self.advertencias.append(
                    f"⚠️  Advertencia: Función '{nombre}' definida múltiples veces "
                    f"(líneas {', '.join(str(l) for l in lineas)}).")
                encontro = True
        if not encontro:
            self.log.append("  ✅ No se encontraron declaraciones duplicadas.")

    # ------------------------------------------------------------------
    def _verificar_asignacion_compuesta(self, tokens):
        """Verifica que variables con += -= etc. estén previamente declaradas."""
        self.log.append("─── Verificación de Asignación Compuesta ───")
        encontro = False
        for i, tok in enumerate(tokens):
            if tok['tipo'] == 'OPERADOR_ASIG_C':
                if i > 0 and tokens[i-1]['tipo'] == 'IDENTIFICADOR':
                    nombre = tokens[i-1]['lexema']
                    if nombre not in self.tabla_simbolos:
                        self.errores.append(
                            f"❌ Error semántico en línea {tok['linea']}: "
                            f"'{nombre} {tok['lexema']}' requiere que '{nombre}' "
                            f"esté declarada previamente.")
                        encontro = True
                    else:
                        self.tabla_simbolos[nombre]['usada'] = True
        if not encontro:
            self.log.append("  ✅ Asignaciones compuestas correctas.")

    # ------------------------------------------------------------------
    def _verificar_condiciones(self, tokens):
        """Verifica que las condiciones de if/while no sean asignaciones."""
        self.log.append("─── Verificación de Condiciones ───")
        encontro = False
        for i, tok in enumerate(tokens):
            if tok['lexema'] in ('if', 'while', 'elif'):
                # Buscar '=' simple (no == ni !=) en la misma línea
                j = i + 1
                while j < len(tokens) and tokens[j]['linea'] == tok['linea']:
                    if tokens[j]['tipo'] == 'DOS_PUNTOS':
                        break
                    if (tokens[j]['tipo'] == 'OPERADOR_ASIG'
                            and j > 0 and tokens[j-1]['tipo'] == 'IDENTIFICADOR'):
                        self.advertencias.append(
                            f"⚠️  Advertencia en línea {tok['linea']}: "
                            f"Posible asignación '=' en condición de '{tok['lexema']}'. "
                            f"¿Quiso usar '=='?")
                        encontro = True
                    j += 1
        if not encontro:
            self.log.append("  ✅ Condiciones válidas.")

    # ------------------------------------------------------------------
    def _verificar_clases(self, tokens):
        """Detecta y registra definiciones de clases."""
        self.log.append("─── Detección de Clases ───")
        encontro = False
        for i, tok in enumerate(tokens):
            if tok['tipo'] == 'RESERVADA' and tok['lexema'] == 'class':
                if i + 1 < len(tokens) and tokens[i+1]['tipo'] == 'IDENTIFICADOR':
                    nombre = tokens[i+1]['lexema']
                    self.tabla_simbolos[nombre] = {
                        'tipo': 'clase',
                        'linea_decl': tok['linea'],
                        'usada': False,
                        'valor': None,
                    }
                    self.log.append(
                        f"  └─ Clase '{nombre}' definida en línea {tok['linea']}")
                    encontro = True
        if not encontro:
            self.log.append("  ℹ️  No se detectaron clases.")

    # ------------------------------------------------------------------
    def _verificar_imports(self, tokens):
        """Detecta y registra módulos importados."""
        self.log.append("─── Detección de Imports ───")
        encontro = False
        for i, tok in enumerate(tokens):
            if tok['tipo'] == 'RESERVADA' and tok['lexema'] in ('import', 'from'):
                modulos = []
                j = i + 1
                while j < len(tokens) and tokens[j]['linea'] == tok['linea']:
                    if tokens[j]['tipo'] == 'IDENTIFICADOR':
                        modulos.append(tokens[j]['lexema'])
                    j += 1
                for mod in modulos:
                    self.tabla_simbolos[mod] = {
                        'tipo': 'módulo',
                        'linea_decl': tok['linea'],
                        'usada': False,
                        'valor': None,
                    }
                if modulos:
                    self.log.append(
                        f"  └─ Import en línea {tok['linea']}: {', '.join(modulos)}")
                    encontro = True
        if not encontro:
            self.log.append("  ℹ️  No se detectaron imports.")

    # ------------------------------------------------------------------
    def _generar_resumen(self, tokens):
        """Genera un resumen estadístico del análisis semántico."""
        self.log.append("─── Resumen del Análisis ───")
        total_vars = sum(1 for v in self.tabla_simbolos.values() if v['tipo'] not in ('función', 'clase', 'módulo', 'parámetro'))
        total_funcs = sum(1 for v in self.tabla_simbolos.values() if v['tipo'] == 'función')
        total_clases = sum(1 for v in self.tabla_simbolos.values() if v['tipo'] == 'clase')
        total_params = sum(1 for v in self.tabla_simbolos.values() if v['tipo'] == 'parámetro')
        self.log.append(f"  📊 Variables: {total_vars}  |  Funciones: {total_funcs}  |  Clases: {total_clases}  |  Parámetros: {total_params}")
        self.log.append(f"  📊 Errores: {len(self.errores)}  |  Advertencias: {len(self.advertencias)}")

    # ── Utilidades ────────────────────────────────────────────────────
    def _extraer_parametros(self, tokens, idx):
        """Extrae nombres de parámetros de una definición de función."""
        params = []
        if idx < len(tokens) and tokens[idx]['tipo'] == 'PARENTESIS_A':
            j = idx + 1
            while j < len(tokens) and tokens[j]['tipo'] != 'PARENTESIS_C':
                if tokens[j]['tipo'] == 'IDENTIFICADOR':
                    params.append(tokens[j]['lexema'])
                j += 1
        return params

    def _inferir_tipo_valor(self, tokens, idx):
        """Infiere el tipo del valor en una asignación."""
        if idx >= len(tokens):
            return 'desconocido'
        tok = tokens[idx]
        if tok['tipo'] == 'ENTERO':
            return 'entero'
        elif tok['tipo'] == 'FLOTANTE':
            return 'flotante'
        elif tok['tipo'] == 'CADENA':
            return 'cadena'
        elif tok['tipo'] == 'RESERVADA' and tok['lexema'] in ('True', 'False'):
            return 'booleano'
        elif tok['tipo'] == 'RESERVADA' and tok['lexema'] == 'None':
            return 'nulo'
        elif tok['tipo'] == 'CORCHETE_A':
            return 'lista'
        elif tok['tipo'] == 'LLAVE_A':
            return 'diccionario'
        elif tok['tipo'] == 'IDENTIFICADOR':
            if tok['lexema'] in self.tabla_simbolos:
                return self.tabla_simbolos[tok['lexema']]['tipo']
            return 'variable'
        return 'expresión'

    def _extraer_valor(self, tokens, idx):
        """Extrae el valor literal si es simple."""
        if idx >= len(tokens):
            return None
        tok = tokens[idx]
        if tok['tipo'] in ('ENTERO', 'FLOTANTE', 'CADENA'):
            return tok['lexema']
        if tok['tipo'] == 'RESERVADA' and tok['lexema'] in ('True', 'False', 'None'):
            return tok['lexema']
        return None

    def _tipo_token(self, tok):
        """Retorna un tipo legible para un token dado."""
        if tok['tipo'] == 'ENTERO':
            return 'entero'
        if tok['tipo'] == 'FLOTANTE':
            return 'flotante'
        if tok['tipo'] == 'CADENA':
            return 'cadena'
        if tok['tipo'] == 'IDENTIFICADOR' and tok['lexema'] in self.tabla_simbolos:
            return self.tabla_simbolos[tok['lexema']]['tipo']
        return None


# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 4: CONSTRUCTOR DEL ÁRBOL DE EXPRESIONES
# ══════════════════════════════════════════════════════════════════════════════

class ConstructorArbol:
    """
    Construye un árbol binario de expresiones matemáticas.
    Respeta la jerarquía de operadores (PEMDAS/BODMAS).
    """

    PRECEDENCIA = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, '^': 3}
    ASOCIATIVIDAD = {'+': 'I', '-': 'I', '*': 'I', '/': 'I', '%': 'I', '^': 'D'}

    def __init__(self):
        self.raiz = None
        self.error = None

    def tokenizar_expresion(self, expresion):
        """Convierte la expresión en una lista de tokens simples."""
        patron = re.compile(
            r'[A-Za-z_][A-Za-z0-9_]*|'
            r'\d+\.?\d*|'
            r'[+\-*/^%()]'
        )
        return patron.findall(expresion)

    def infija_a_postfija(self, tokens):
        """
        Convierte notación infija a postfija usando el Algoritmo Shunting-Yard.
        Retorna la lista en notación postfija.
        """
        salida = []
        pila_op = []
        pasos = []

        pasos.append("─── Algoritmo Shunting-Yard (Infija → Postfija) ───")

        for token in tokens:
            if re.match(r'^[A-Za-z_][A-Za-z0-9_]*$|^\d+\.?\d*$', token):
                # Es operando
                salida.append(token)
                pasos.append(
                    f"  Operando '{token}' → salida: {salida}")
            elif token in self.PRECEDENCIA:
                # Es operador
                while (pila_op and
                       pila_op[-1] != '(' and
                       pila_op[-1] in self.PRECEDENCIA and
                       (self.PRECEDENCIA[pila_op[-1]] > self.PRECEDENCIA[token] or
                        (self.PRECEDENCIA[pila_op[-1]] == self.PRECEDENCIA[token] and
                         self.ASOCIATIVIDAD[token] == 'I'))):
                    op = pila_op.pop()
                    salida.append(op)
                    pasos.append(
                        f"  Operador '{op}' desapilado → salida: {salida}")
                pila_op.append(token)
                pasos.append(
                    f"  Operador '{token}' → pila: {pila_op}")
            elif token == '(':
                pila_op.append(token)
                pasos.append(f"  '(' → pila: {pila_op}")
            elif token == ')':
                while pila_op and pila_op[-1] != '(':
                    op = pila_op.pop()
                    salida.append(op)
                    pasos.append(
                        f"  Desapilar por ')' → '{op}' a salida: {salida}")
                if pila_op:
                    pila_op.pop()  # Eliminar '('
                    pasos.append(f"  '(' descartado de pila")
                else:
                    self.error = "Paréntesis desbalanceados."
                    return None, pasos

        while pila_op:
            op = pila_op.pop()
            if op == '(':
                self.error = "Paréntesis desbalanceados."
                return None, pasos
            salida.append(op)
            pasos.append(
                f"  Vaciando pila: '{op}' → salida: {salida}")

        pasos.append(f"\n  ✅ Postfija final: {' '.join(salida)}")
        return salida, pasos

    def construir_desde_postfija(self, postfija):
        """
        Construye el árbol binario a partir de la notación postfija.
        Retorna la raíz del árbol.
        """
        pila = []
        for token in postfija:
            nodo = NodoArbol(token)
            if token in self.PRECEDENCIA:
                if len(pila) < 2:
                    self.error = f"Expresión malformada cerca de '{token}'."
                    return None
                nodo.derecho = pila.pop()
                nodo.izquierdo = pila.pop()
            pila.append(nodo)

        if len(pila) != 1:
            self.error = "Expresión inválida: operandos sobrantes."
            return None
        return pila[0]

    def construir(self, expresion):
        """
        Método principal: recibe la expresión y construye el árbol.
        Retorna (raiz, postfija, pasos_shunting_yard)
        """
        self.error = None
        # Eliminar espacios
        expresion_limpia = expresion.replace(' ', '')
        tokens = self.tokenizar_expresion(expresion_limpia)

        if not tokens:
            self.error = "Expresión vacía."
            return None, [], []

        postfija, pasos = self.infija_a_postfija(tokens)
        if self.error:
            return None, [], pasos

        raiz = self.construir_desde_postfija(postfija)
        self.raiz = raiz
        return raiz, postfija, pasos


# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 5: RECORRIDOS Y VISUALIZACIÓN DEL ÁRBOL
# ══════════════════════════════════════════════════════════════════════════════

class RecorridosArbol:
    """Implementa los recorridos clásicos del árbol binario."""

    def preorden(self, nodo, resultado=None):
        """Recorrido Preorden: Raíz → Izquierdo → Derecho (Notación Prefija)."""
        if resultado is None:
            resultado = []
        if nodo:
            resultado.append(nodo.valor)
            self.preorden(nodo.izquierdo, resultado)
            self.preorden(nodo.derecho, resultado)
        return resultado

    def inorden(self, nodo, resultado=None):
        """Recorrido Inorden: Izquierdo → Raíz → Derecho (Notación Infija)."""
        if resultado is None:
            resultado = []
        if nodo:
            # Agregar paréntesis si es nodo interno
            if not nodo.es_hoja():
                resultado.append('(')
            self.inorden(nodo.izquierdo, resultado)
            resultado.append(nodo.valor)
            self.inorden(nodo.derecho, resultado)
            if not nodo.es_hoja():
                resultado.append(')')
        return resultado

    def postorden(self, nodo, resultado=None):
        """Recorrido Postorden: Izquierdo → Derecho → Raíz (Notación Postfija)."""
        if resultado is None:
            resultado = []
        if nodo:
            self.postorden(nodo.izquierdo, resultado)
            self.postorden(nodo.derecho, resultado)
            resultado.append(nodo.valor)
        return resultado

    def inorden_simple(self, nodo, resultado=None):
        """Inorden sin paréntesis adicionales."""
        if resultado is None:
            resultado = []
        if nodo:
            self.inorden_simple(nodo.izquierdo, resultado)
            resultado.append(nodo.valor)
            self.inorden_simple(nodo.derecho, resultado)
        return resultado


class VisualizadorArbol:
    """
    Genera representaciones visuales del árbol:
    - ASCII art para texto
    - Datos para Canvas de tkinter
    """

    def generar_ascii(self, raiz):
        """Genera representación ASCII del árbol."""
        if raiz is None:
            return "  (árbol vacío)"

        lineas = []
        self._generar_ascii_recursivo(raiz, "", True, lineas)
        return '\n'.join(lineas)

    def _generar_ascii_recursivo(self, nodo, prefijo, es_ultimo, lineas):
        """Recursión para generar el árbol ASCII."""
        if nodo is None:
            return

        conector = "└── " if es_ultimo else "├── "
        lineas.append(prefijo + conector + str(nodo.valor))

        hijos = [h for h in [nodo.izquierdo, nodo.derecho] if h is not None]
        extensión = "    " if es_ultimo else "│   "

        for i, hijo in enumerate(hijos):
            es_ultimo_hijo = (i == len(hijos) - 1)
            self._generar_ascii_recursivo(
                hijo, prefijo + extensión, es_ultimo_hijo, lineas)

    def calcular_posiciones(self, raiz):
        """
        Calcula las posiciones (x, y) de cada nodo para dibujarlo en Canvas.
        Retorna lista de (nodo, x, y) y lista de (x1, y1, x2, y2) para aristas.
        """
        nodos = []
        aristas = []
        if raiz is None:
            return nodos, aristas

        # Calcular altura del árbol
        altura = self._altura(raiz)

        # Primera pasada: asignar posición horizontal (inorden)
        posicion_x = [0]
        self._asignar_x(raiz, posicion_x, nodos)

        # Asignar posición vertical según profundidad
        nodos_con_pos = {}
        for nodo, idx_x in nodos:
            nodos_con_pos[id(nodo)] = [nodo, idx_x, None]

        self._asignar_y(raiz, 0, nodos_con_pos)

        # Convertir índices a coordenadas
        resultado_nodos = []
        for key, (nodo, ix, depth) in nodos_con_pos.items():
            if depth is not None:
                resultado_nodos.append((nodo, ix, depth))

        # Calcular aristas
        self._calcular_aristas(raiz, nodos_con_pos, aristas)

        return resultado_nodos, aristas

    def _altura(self, nodo):
        if nodo is None:
            return 0
        return 1 + max(self._altura(nodo.izquierdo), self._altura(nodo.derecho))

    def _asignar_x(self, nodo, contador, lista):
        """Asignación inorden de posición X."""
        if nodo is None:
            return
        self._asignar_x(nodo.izquierdo, contador, lista)
        lista.append((nodo, contador[0]))
        contador[0] += 1
        self._asignar_x(nodo.derecho, contador, lista)

    def _asignar_y(self, nodo, depth, dic):
        """Asignar profundidad (Y) a cada nodo."""
        if nodo is None:
            return
        if id(nodo) in dic:
            dic[id(nodo)][2] = depth
        self._asignar_y(nodo.izquierdo, depth + 1, dic)
        self._asignar_y(nodo.derecho, depth + 1, dic)

    def _calcular_aristas(self, nodo, dic, aristas):
        """Genera las aristas entre nodos padre-hijo."""
        if nodo is None:
            return
        for hijo in [nodo.izquierdo, nodo.derecho]:
            if hijo and id(nodo) in dic and id(hijo) in dic:
                aristas.append((id(nodo), id(hijo)))
            self._calcular_aristas(hijo, dic, aristas)


# ══════════════════════════════════════════════════════════════════════════════
#  MÓDULO 6: ALGORITMO DE AGRUPACIÓN PASO A PASO
# ══════════════════════════════════════════════════════════════════════════════

class AlgoritmoAgrupacion:
    """
    Implementa el 'Algoritmo de Clase': reconstrucción de la expresión infija
    a partir de la notación postfija, añadiendo paréntesis nivel por nivel.
    Simula el método manual de agrupación paso a paso.
    """

    def generar_pasos(self, raiz, postfija):
        """
        Genera el procedimiento completo de agrupación.
        Retorna una lista de strings con cada paso.
        """
        pasos = []
        pasos.append("╔══════════════════════════════════════════════════════╗")
        pasos.append("║         ALGORITMO DE AGRUPACIÓN PASO A PASO         ║")
        pasos.append("╚══════════════════════════════════════════════════════╝")
        pasos.append("")
        pasos.append(f"📌 Notación Postfija (Postorden): {' '.join(postfija)}")
        pasos.append("")
        pasos.append("━━━━ PROCEDIMIENTO DE RECONSTRUCCIÓN NIVEL A NIVEL ━━━━")
        pasos.append("")

        # Generar pasos nivel por nivel desde las hojas hasta la raíz
        self._generar_pasos_recursivo(raiz, pasos, 1)

        pasos.append("")
        pasos.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        pasos.append("")

        # Notaciones finales
        rec = RecorridosArbol()
        preorden_lista = rec.preorden(raiz)
        inorden_lista = rec.inorden(raiz)
        postorden_lista = rec.postorden(raiz)

        pasos.append("📊 RESUMEN DE NOTACIONES:")
        pasos.append(f"  • Prefija  (Preorden) : {' '.join(preorden_lista)}")
        pasos.append(
            f"  • Infija   (Inorden)  : {''.join(inorden_lista)}")
        pasos.append(f"  • Postfija (Postorden): {' '.join(postorden_lista)}")

        return pasos

    def _generar_pasos_recursivo(self, nodo, pasos, nivel):
        """Genera los pasos de agrupación de forma recursiva."""
        if nodo is None or nodo.es_hoja():
            return

        # Primero procesar hijos
        self._generar_pasos_recursivo(nodo.izquierdo, pasos, nivel + 1)
        self._generar_pasos_recursivo(nodo.derecho, pasos, nivel + 1)

        # Construir expresión de este subárbol
        izq = self._expresion_subárbol(nodo.izquierdo)
        der = self._expresion_subárbol(nodo.derecho)

        pasos.append(f"Paso {nivel}: Agrupar operación '{nodo.valor}'")
        pasos.append(f"  Izquierdo : {izq}")
        pasos.append(f"  Operador  : {nodo.valor}")
        pasos.append(f"  Derecho   : {der}")
        pasos.append(f"  Resultado : ({izq} {nodo.valor} {der})")
        pasos.append("")

    def _expresion_subárbol(self, nodo):
        """Genera la expresión infija de un subárbol."""
        if nodo is None:
            return ""
        if nodo.es_hoja():
            return nodo.valor
        izq = self._expresion_subárbol(nodo.izquierdo)
        der = self._expresion_subárbol(nodo.derecho)
        return f"({izq} {nodo.valor} {der})"



# =============================================================================
#  MÓDULO 7: INTERFAZ GRÁFICA PRINCIPAL  — Diseño Moderno v2.0
# =============================================================================

class AplicacionCompilador:
    """
    Clase principal que gestiona la interfaz gráfica completa
    del Compilador Integral Educativo — Diseño Moderno v2.0
    """

    # Paleta: Deep Space + Neon Accents
    COLOR_FONDO        = "#0a0e1a"
    COLOR_SUPERFICIE   = "#0f1626"
    COLOR_PANEL        = "#111827"
    COLOR_BORDE        = "#1e293b"
    COLOR_ACENTO       = "#1e293b"

    COLOR_PRIMARIO     = "#6366f1"
    COLOR_PRIMARIO_H   = "#818cf8"
    COLOR_SECUNDARIO   = "#0ea5e9"
    COLOR_SECUNDARIO_H = "#38bdf8"
    COLOR_PELIGRO      = "#ef4444"
    COLOR_PELIGRO_H    = "#f87171"

    COLOR_EXITO        = "#10b981"
    COLOR_ADVERTENCIA  = "#f59e0b"
    COLOR_ERROR        = "#ef4444"

    COLOR_TEXTO        = "#f1f5f9"
    COLOR_TEXTO_DIM    = "#64748b"
    COLOR_TEXTO_MED    = "#94a3b8"

    COLOR_EDITOR_BG    = "#080c14"
    COLOR_EDITOR_FG    = "#e2e8f0"

    FUENTE_CODIGO  = ("Consolas", 11)
    FUENTE_TITULO  = ("Segoe UI", 13, "bold")
    FUENTE_NORMAL  = ("Segoe UI", 10)
    FUENTE_SMALL   = ("Segoe UI", 9)
    FUENTE_BADGE   = ("Segoe UI", 8, "bold")
    FUENTE_H1      = ("Segoe UI", 15, "bold")

    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Compilador Integral Educativo")
        self.ventana.geometry("1280x780")
        self.ventana.minsize(960, 620)
        self.ventana.configure(bg=self.COLOR_FONDO)

        self.lexico       = AnalizadorLexico()
        self.sintactico   = AnalizadorSintactico()
        self.semantico    = AnalizadorSemantico()
        self.constructor  = ConstructorArbol()
        self.recorridos   = RecorridosArbol()
        self.visualizador = VisualizadorArbol()
        self.agrupador    = AlgoritmoAgrupacion()

        self.tokens_actuales = []
        self.raiz_arbol      = None
        self.postfija_actual = []
        self.nodos_canvas    = {}

        self._construir_interfaz()
        self._aplicar_estilos_ttk()

    # ------------------------------------------------------------------
    def _construir_interfaz(self):
        self._crear_topbar()
        self._crear_cuerpo()
        self._crear_statusbar()

    # ── TOP BAR ────────────────────────────────────────────────────────
    def _crear_topbar(self):
        topbar = tk.Frame(self.ventana, bg="#0d1117", height=56)
        topbar.pack(fill=tk.X, side=tk.TOP)
        topbar.pack_propagate(False)

        sep = tk.Frame(self.ventana, bg=self.COLOR_PRIMARIO, height=2)
        sep.pack(fill=tk.X, side=tk.TOP)

        logo_frame = tk.Frame(topbar, bg="#0d1117")
        logo_frame.pack(side=tk.LEFT, padx=(18, 0))

        tk.Label(logo_frame, text="⬡", font=("Segoe UI", 22, "bold"),
                 bg="#0d1117", fg=self.COLOR_PRIMARIO).pack(side=tk.LEFT, padx=(0, 8))

        title_frame = tk.Frame(logo_frame, bg="#0d1117")
        title_frame.pack(side=tk.LEFT)
        tk.Label(title_frame, text="COMPILADOR INTEGRAL",
                 font=("Segoe UI", 12, "bold"),
                 bg="#0d1117", fg=self.COLOR_TEXTO).pack(anchor=tk.W)
        tk.Label(title_frame, text="Educativo  •  v2.0",
                 font=self.FUENTE_SMALL,
                 bg="#0d1117", fg=self.COLOR_TEXTO_DIM).pack(anchor=tk.W)

        center = tk.Frame(topbar, bg="#0d1117")
        center.pack(side=tk.LEFT, padx=30)
        tk.Label(center, text="CONTEXTO", font=self.FUENTE_BADGE,
                 bg="#0d1117", fg=self.COLOR_TEXTO_DIM).pack()
        self.lbl_contexto = tk.Label(center, text="—",
                                      font=("Segoe UI", 10, "bold"),
                                      bg="#0d1117", fg=self.COLOR_PRIMARIO,
                                      width=12)
        self.lbl_contexto.pack()

        btn_frame = tk.Frame(topbar, bg="#0d1117")
        btn_frame.pack(side=tk.RIGHT, padx=18)

        self.btn_ejemplos = self._crear_boton_moderno(
            btn_frame, "📋  Ejemplos", self._mostrar_ejemplos,
            self.COLOR_SECUNDARIO, self.COLOR_SECUNDARIO_H)
        self.btn_ejemplos.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_limpiar = self._crear_boton_moderno(
            btn_frame, "✕  Limpiar", self.limpiar_todo,
            "#1e293b", "#334155", fg_color=self.COLOR_TEXTO_MED)
        self.btn_limpiar.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_analizar = self._crear_boton_moderno(
            btn_frame, "▶  Analizar", self.ejecutar_analisis,
            self.COLOR_PRIMARIO, self.COLOR_PRIMARIO_H, bold=True, padx=22)
        self.btn_analizar.pack(side=tk.LEFT)

    def _crear_boton_moderno(self, parent, texto, comando,
                              bg, bg_hover, fg_color="white",
                              bold=False, padx=16):
        font_w = "bold" if bold else "normal"
        btn = tk.Button(
            parent, text=texto, command=comando,
            bg=bg, fg=fg_color,
            font=("Segoe UI", 10, font_w),
            relief=tk.FLAT, padx=padx, pady=7, bd=0,
            cursor="hand2",
            activebackground=bg_hover, activeforeground="white")
        btn.bind("<Enter>", lambda e, b=btn, c=bg_hover: b.configure(bg=c))
        btn.bind("<Leave>", lambda e, b=btn, c=bg:       b.configure(bg=c))
        return btn

    # ── CUERPO ─────────────────────────────────────────────────────────
    def _crear_cuerpo(self):
        outer = tk.Frame(self.ventana, bg=self.COLOR_FONDO)
        outer.pack(fill=tk.BOTH, expand=True, padx=10, pady=(8, 0))

        self.marco_principal = tk.PanedWindow(
            outer, orient=tk.HORIZONTAL,
            bg=self.COLOR_FONDO, sashwidth=8,
            sashrelief=tk.FLAT, sashpad=0,
            relief=tk.FLAT, bd=0)
        self.marco_principal.pack(fill=tk.BOTH, expand=True)

        self._crear_panel_entrada()
        self._crear_panel_resultados()

    def _crear_panel_entrada(self):
        card = tk.Frame(self.marco_principal,
                        bg=self.COLOR_SUPERFICIE, relief=tk.FLAT, bd=0)
        self.marco_principal.add(card, minsize=270, width=340)

        header = tk.Frame(card, bg=self.COLOR_SUPERFICIE)
        header.pack(fill=tk.X, padx=12, pady=(12, 0))
        tk.Label(header, text="ENTRADA", font=self.FUENTE_BADGE,
                 bg=self.COLOR_SUPERFICIE, fg=self.COLOR_TEXTO_DIM).pack(side=tk.LEFT)
        tk.Label(header, text=" código o expresión ",
                 font=self.FUENTE_BADGE,
                 bg=self.COLOR_BORDE, fg=self.COLOR_TEXTO_MED,
                 padx=6, pady=2).pack(side=tk.RIGHT)

        tk.Frame(card, bg=self.COLOR_BORDE, height=1).pack(
            fill=tk.X, padx=12, pady=(8, 0))

        editor_frame = tk.Frame(card, bg=self.COLOR_EDITOR_BG)
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        self.txt_entrada = tk.Text(
            editor_frame,
            font=self.FUENTE_CODIGO,
            bg=self.COLOR_EDITOR_BG, fg=self.COLOR_EDITOR_FG,
            insertbackground=self.COLOR_PRIMARIO,
            selectbackground="#312e81",
            selectforeground=self.COLOR_TEXTO,
            relief=tk.FLAT, padx=14, pady=12,
            wrap=tk.NONE, undo=True, tabs=("3c",),
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=self.COLOR_BORDE,
            highlightcolor=self.COLOR_PRIMARIO)

        sy = tk.Scrollbar(editor_frame, orient=tk.VERTICAL,
                          command=self.txt_entrada.yview,
                          bg=self.COLOR_PANEL, width=8)
        sx = tk.Scrollbar(editor_frame, orient=tk.HORIZONTAL,
                          command=self.txt_entrada.xview,
                          bg=self.COLOR_PANEL, width=8)
        self.txt_entrada.configure(yscrollcommand=sy.set,
                                   xscrollcommand=sx.set)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        self.txt_entrada.pack(fill=tk.BOTH, expand=True)
        self.txt_entrada.bind("<KeyRelease>", self._actualizar_contexto)
        self.txt_entrada.insert("1.0", "(((A-B)/(C-D))*E)+((A+B)*C+D)")

        footer = tk.Frame(card, bg=self.COLOR_SUPERFICIE)
        footer.pack(fill=tk.X, padx=12, pady=(0, 10))
        tk.Label(footer,
                 text="Ctrl+Z  undo   •   Ctrl+A  seleccionar todo",
                 font=self.FUENTE_BADGE,
                 bg=self.COLOR_SUPERFICIE,
                 fg=self.COLOR_TEXTO_DIM).pack(side=tk.LEFT)

    # ── PANEL RESULTADOS ───────────────────────────────────────────────
    def _crear_panel_resultados(self):
        card = tk.Frame(self.marco_principal,
                        bg=self.COLOR_FONDO, relief=tk.FLAT, bd=0)
        self.marco_principal.add(card, minsize=420)

        self.notebook = ttk.Notebook(card, style="Modern.TNotebook")
        self.notebook.pack(fill=tk.BOTH, expand=True)

        f1 = tk.Frame(self.notebook, bg=self.COLOR_SUPERFICIE)
        self.notebook.add(f1, text="  🔤  Léxico  ")
        self._crear_tab_lexico(f1)

        f2 = tk.Frame(self.notebook, bg=self.COLOR_SUPERFICIE)
        self.notebook.add(f2, text="  🔧  Sintáctico  ")
        self._crear_tab_sintactico(f2)

        f2b = tk.Frame(self.notebook, bg=self.COLOR_SUPERFICIE)
        self.notebook.add(f2b, text="  🧠  Semántico  ")
        self._crear_tab_semantico(f2b)

        f3 = tk.Frame(self.notebook, bg=self.COLOR_SUPERFICIE)
        self.notebook.add(f3, text="  🌳  Árbol  ")
        self._crear_tab_arbol(f3)

        f4 = tk.Frame(self.notebook, bg=self.COLOR_SUPERFICIE)
        self.notebook.add(f4, text="  📊  Recorridos  ")
        self._crear_tab_recorridos(f4)

    def _crear_encabezado_tab(self, padre, icono, titulo, con_badge=False):
        header = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        header.pack(fill=tk.X, padx=14, pady=(14, 0))
        tk.Label(header, text=f"{icono}  {titulo}",
                 font=("Segoe UI", 11, "bold"),
                 bg=self.COLOR_SUPERFICIE, fg=self.COLOR_TEXTO).pack(side=tk.LEFT)
        badge = None
        if con_badge:
            badge = tk.Label(header, text="",
                             font=self.FUENTE_BADGE,
                             bg=self.COLOR_ACENTO, fg=self.COLOR_TEXTO_DIM,
                             padx=8, pady=3)
            badge.pack(side=tk.RIGHT)
        tk.Frame(padre, bg=self.COLOR_BORDE, height=1).pack(
            fill=tk.X, padx=14, pady=(8, 0))
        return badge

    # ── TAB LÉXICO ────────────────────────────────────────────────────
    def _crear_tab_lexico(self, padre):
        self.lbl_total_tokens = self._crear_encabezado_tab(
            padre, "🔤", "Tabla de Tokens", con_badge=True)

        frame_tabla = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=14, pady=10)

        columnas = ('#', 'Lexema', 'Tipo', 'Línea', 'Col')
        self.tabla_tokens = ttk.Treeview(
            frame_tabla, columns=columnas, show='headings',
            style="Modern.Treeview")
        anchos = {'#': 40, 'Lexema': 160, 'Tipo': 130, 'Línea': 55, 'Col': 55}
        for col in columnas:
            self.tabla_tokens.heading(col, text=col)
            self.tabla_tokens.column(col, width=anchos[col],
                                     minwidth=30, anchor=tk.CENTER)

        sy = tk.Scrollbar(frame_tabla, orient=tk.VERTICAL,
                          command=self.tabla_tokens.yview,
                          bg=self.COLOR_PANEL, width=8)
        sx = tk.Scrollbar(frame_tabla, orient=tk.HORIZONTAL,
                          command=self.tabla_tokens.xview,
                          bg=self.COLOR_PANEL, width=8)
        self.tabla_tokens.configure(yscrollcommand=sy.set,
                                    xscrollcommand=sx.set)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        self.tabla_tokens.pack(fill=tk.BOTH, expand=True)

    # ── TAB SINTÁCTICO ────────────────────────────────────────────────
    def _crear_tab_sintactico(self, padre):
        self.lbl_estado_sint = self._crear_encabezado_tab(
            padre, "🔧", "Log de Análisis Sintáctico", con_badge=True)
        self.lbl_estado_sint.config(text=" — ")

        self.txt_sintactico = tk.Text(
            padre, font=self.FUENTE_CODIGO,
            bg=self.COLOR_EDITOR_BG, fg=self.COLOR_EDITOR_FG,
            relief=tk.FLAT, padx=16, pady=14,
            state=tk.DISABLED, wrap=tk.WORD,
            borderwidth=0, highlightthickness=0)
        sy = tk.Scrollbar(padre, command=self.txt_sintactico.yview,
                          bg=self.COLOR_PANEL, width=8)
        sy.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 14), pady=10)
        self.txt_sintactico.pack(fill=tk.BOTH, expand=True,
                                  padx=(14, 0), pady=10)
        self.txt_sintactico.configure(yscrollcommand=sy.set)

        self.txt_sintactico.tag_configure("ok",          foreground=self.COLOR_EXITO)
        self.txt_sintactico.tag_configure("error",       foreground=self.COLOR_ERROR)
        self.txt_sintactico.tag_configure("advertencia", foreground=self.COLOR_ADVERTENCIA)
        self.txt_sintactico.tag_configure("info",        foreground="#60a5fa")
        self.txt_sintactico.tag_configure("titulo",
            foreground=self.COLOR_PRIMARIO_H,
            font=("Segoe UI", 10, "bold"))

    # ── TAB SEMÁNTICO ─────────────────────────────────────────────────
    def _crear_tab_semantico(self, padre):
        # --- Encabezado con badge de estado ---
        self.lbl_estado_sem = self._crear_encabezado_tab(
            padre, "🧠", "Log de Análisis Semántico", con_badge=True)
        self.lbl_estado_sem.config(text=" — ")

        # --- Área de texto para el log semántico ---
        frame_sup = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        frame_sup.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.txt_semantico = tk.Text(
            frame_sup, font=self.FUENTE_CODIGO,
            bg=self.COLOR_EDITOR_BG, fg=self.COLOR_EDITOR_FG,
            relief=tk.FLAT, padx=16, pady=14,
            state=tk.DISABLED, wrap=tk.WORD,
            borderwidth=0, highlightthickness=0)
        sy = tk.Scrollbar(frame_sup, command=self.txt_semantico.yview,
                          bg=self.COLOR_PANEL, width=8)
        sy.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 14), pady=10)
        self.txt_semantico.pack(fill=tk.BOTH, expand=True,
                                 padx=(14, 0), pady=10)
        self.txt_semantico.configure(yscrollcommand=sy.set)

        self.txt_semantico.tag_configure("ok",          foreground=self.COLOR_EXITO)
        self.txt_semantico.tag_configure("error",       foreground=self.COLOR_ERROR)
        self.txt_semantico.tag_configure("advertencia", foreground=self.COLOR_ADVERTENCIA)
        self.txt_semantico.tag_configure("info",        foreground="#60a5fa")
        self.txt_semantico.tag_configure("titulo",
            foreground=self.COLOR_PRIMARIO_H,
            font=("Segoe UI", 10, "bold"))

        # --- Tabla de Símbolos ---
        tk.Frame(padre, bg=self.COLOR_BORDE, height=1).pack(
            fill=tk.X, padx=14, pady=(0, 0))
        hdr_ts = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        hdr_ts.pack(fill=tk.X, padx=14, pady=(4, 0))
        tk.Label(hdr_ts, text="📋  Tabla de Símbolos",
                 font=("Segoe UI", 10, "bold"),
                 bg=self.COLOR_SUPERFICIE, fg=self.COLOR_ADVERTENCIA).pack(
            side=tk.LEFT)

        frame_ts = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        frame_ts.pack(fill=tk.BOTH, expand=True, padx=14, pady=(4, 10))

        cols_ts = ('Nombre', 'Tipo', 'Línea', 'Valor', 'Usada')
        self.tabla_simbolos_tv = ttk.Treeview(
            frame_ts, columns=cols_ts, show='headings',
            style="Modern.Treeview", height=5)
        anchos_ts = {'Nombre': 120, 'Tipo': 100, 'Línea': 55,
                     'Valor': 110, 'Usada': 55}
        for col in cols_ts:
            self.tabla_simbolos_tv.heading(col, text=col)
            self.tabla_simbolos_tv.column(
                col, width=anchos_ts[col], minwidth=30, anchor=tk.CENTER)
        sy2 = tk.Scrollbar(frame_ts, orient=tk.VERTICAL,
                           command=self.tabla_simbolos_tv.yview,
                           bg=self.COLOR_PANEL, width=8)
        self.tabla_simbolos_tv.configure(yscrollcommand=sy2.set)
        sy2.pack(side=tk.RIGHT, fill=tk.Y)
        self.tabla_simbolos_tv.pack(fill=tk.BOTH, expand=True)

    # ── TAB ÁRBOL ─────────────────────────────────────────────────────
    def _crear_tab_arbol(self, padre):
        header = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        header.pack(fill=tk.X, padx=14, pady=(14, 0))
        tk.Label(header, text="🌳  Árbol Binario de Expresiones",
                 font=("Segoe UI", 11, "bold"),
                 bg=self.COLOR_SUPERFICIE, fg=self.COLOR_TEXTO).pack(side=tk.LEFT)

        vista_frame = tk.Frame(header, bg="#1e293b")
        vista_frame.pack(side=tk.RIGHT)
        self.modo_arbol = tk.StringVar(value="canvas")
        for txt, val in [("Canvas", "canvas"), ("ASCII", "ascii")]:
            tk.Radiobutton(
                vista_frame, text=txt,
                variable=self.modo_arbol, value=val,
                command=self._cambiar_vista_arbol,
                bg="#1e293b", fg=self.COLOR_TEXTO_MED,
                selectcolor="#1e293b",
                activebackground="#1e293b",
                font=self.FUENTE_SMALL, cursor="hand2",
                relief=tk.FLAT, indicatoron=True
            ).pack(side=tk.LEFT, padx=8, pady=4)

        tk.Frame(padre, bg=self.COLOR_BORDE, height=1).pack(
            fill=tk.X, padx=14, pady=(8, 0))

        contenedor = tk.Frame(padre, bg=self.COLOR_EDITOR_BG)
        contenedor.pack(fill=tk.BOTH, expand=True, padx=14, pady=10)
        self.frame_arbol_contenedor = contenedor

        self.frame_canvas_arbol = tk.Frame(contenedor, bg=self.COLOR_EDITOR_BG)
        self.frame_canvas_arbol.pack(fill=tk.BOTH, expand=True)

        self.canvas_arbol = tk.Canvas(
            self.frame_canvas_arbol,
            bg=self.COLOR_EDITOR_BG, highlightthickness=0)
        cy = tk.Scrollbar(self.frame_canvas_arbol, orient=tk.VERTICAL,
                          command=self.canvas_arbol.yview,
                          bg=self.COLOR_PANEL, width=8)
        cx = tk.Scrollbar(self.frame_canvas_arbol, orient=tk.HORIZONTAL,
                          command=self.canvas_arbol.xview,
                          bg=self.COLOR_PANEL, width=8)
        self.canvas_arbol.configure(yscrollcommand=cy.set,
                                    xscrollcommand=cx.set)
        cy.pack(side=tk.RIGHT, fill=tk.Y)
        cx.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas_arbol.pack(fill=tk.BOTH, expand=True)

        self.frame_ascii_arbol = tk.Frame(contenedor, bg=self.COLOR_EDITOR_BG)
        self.txt_ascii_arbol = tk.Text(
            self.frame_ascii_arbol, font=("Consolas", 12),
            bg=self.COLOR_EDITOR_BG, fg=self.COLOR_EXITO,
            relief=tk.FLAT, padx=16, pady=16,
            state=tk.DISABLED, borderwidth=0, highlightthickness=0)
        sa = tk.Scrollbar(self.frame_ascii_arbol,
                          command=self.txt_ascii_arbol.yview,
                          bg=self.COLOR_PANEL, width=8)
        sa.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_ascii_arbol.pack(fill=tk.BOTH, expand=True)
        self.txt_ascii_arbol.configure(yscrollcommand=sa.set)

        self.lbl_sin_arbol = tk.Label(
            self.frame_canvas_arbol,
            text="Ingresa una expresión matemática\npara generar el árbol de expresiones.",
            font=("Segoe UI", 12),
            bg=self.COLOR_EDITOR_BG, fg=self.COLOR_TEXTO_DIM,
            justify=tk.CENTER)
        self.lbl_sin_arbol.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    # ── TAB RECORRIDOS ────────────────────────────────────────────────
    def _crear_tab_recorridos(self, padre):
        self._crear_encabezado_tab(padre, "📊",
                                   "Recorridos y Algoritmo de Agrupación")

        row = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        row.pack(fill=tk.X, padx=14, pady=(10, 0))

        specs = [
            ("Preorden",  "txt_preorden",  "#818cf8", "PREFIJA"),
            ("Inorden",   "txt_inorden",   self.COLOR_EXITO, "INFIJA"),
            ("Postorden", "txt_postorden", "#f472b6", "POSTFIJA"),
        ]
        for titulo, var_name, color, badge in specs:
            card = tk.Frame(row, bg=self.COLOR_PANEL,
                            highlightthickness=1,
                            highlightbackground=self.COLOR_BORDE)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
            hdr = tk.Frame(card, bg=self.COLOR_PANEL)
            hdr.pack(fill=tk.X, padx=8, pady=(6, 2))
            tk.Label(hdr, text=titulo, font=("Segoe UI", 9, "bold"),
                     bg=self.COLOR_PANEL, fg=color).pack(side=tk.LEFT)
            tk.Label(hdr, text=badge, font=self.FUENTE_BADGE,
                     bg=color, fg="#0a0e1a", padx=5, pady=1).pack(side=tk.RIGHT)
            txt = tk.Text(card, height=3, font=self.FUENTE_CODIGO,
                          bg=self.COLOR_EDITOR_BG, fg=color,
                          wrap=tk.WORD, relief=tk.FLAT,
                          padx=8, pady=6, state=tk.DISABLED,
                          borderwidth=0, highlightthickness=0)
            txt.pack(fill=tk.X, padx=4, pady=(0, 6))
            setattr(self, var_name, txt)

        tk.Frame(padre, bg=self.COLOR_BORDE, height=1).pack(
            fill=tk.X, padx=14, pady=(10, 0))
        tk.Label(padre, text="  Procedimiento Paso a Paso",
                 font=("Segoe UI", 10, "bold"),
                 bg=self.COLOR_SUPERFICIE, fg=self.COLOR_ADVERTENCIA).pack(
            anchor=tk.W, padx=14, pady=(8, 0))

        proc_outer = tk.Frame(padre, bg=self.COLOR_SUPERFICIE)
        proc_outer.pack(fill=tk.BOTH, expand=True, padx=14, pady=(4, 10))

        self.txt_procedimiento = tk.Text(
            proc_outer, font=self.FUENTE_CODIGO,
            bg=self.COLOR_EDITOR_BG, fg=self.COLOR_EDITOR_FG,
            relief=tk.FLAT, padx=14, pady=12,
            state=tk.DISABLED, wrap=tk.WORD,
            borderwidth=0, highlightthickness=0)
        sp = tk.Scrollbar(proc_outer, command=self.txt_procedimiento.yview,
                          bg=self.COLOR_PANEL, width=8)
        sp.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_procedimiento.pack(fill=tk.BOTH, expand=True)
        self.txt_procedimiento.configure(yscrollcommand=sp.set)

        self.txt_procedimiento.tag_configure(
            "paso", foreground=self.COLOR_ADVERTENCIA,
            font=("Segoe UI", 10, "bold"))
        self.txt_procedimiento.tag_configure(
            "resultado", foreground=self.COLOR_EXITO)
        self.txt_procedimiento.tag_configure(
            "titulo", foreground=self.COLOR_PRIMARIO_H,
            font=("Consolas", 10, "bold"))

    # ── STATUS BAR ────────────────────────────────────────────────────
    def _crear_statusbar(self):
        tk.Frame(self.ventana, bg=self.COLOR_BORDE, height=1).pack(fill=tk.X)
        bar = tk.Frame(self.ventana, bg="#0d1117", height=28)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)
        self.lbl_estado = tk.Label(
            bar,
            text="  Listo  •  Ingresa código o una expresión y presiona Analizar",
            font=self.FUENTE_SMALL, bg="#0d1117", fg=self.COLOR_TEXTO_DIM,
            anchor=tk.W)
        self.lbl_estado.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8, pady=5)
        tk.Label(bar, text="Python + tkinter  •  v2.0  ",
                 font=self.FUENTE_SMALL, bg="#0d1117",
                 fg=self.COLOR_TEXTO_DIM).pack(side=tk.RIGHT, pady=5)

    # ── ESTILOS TTK ───────────────────────────────────────────────────
    def _aplicar_estilos_ttk(self):
        style = ttk.Style()
        style.theme_use('default')

        style.configure("Modern.TNotebook",
                        background=self.COLOR_FONDO,
                        borderwidth=0, tabmargins=[0, 0, 0, 0])
        style.configure("Modern.TNotebook.Tab",
                        background=self.COLOR_PANEL,
                        foreground=self.COLOR_TEXTO_DIM,
                        padding=[14, 8],
                        font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Modern.TNotebook.Tab",
                  background=[("selected", self.COLOR_SUPERFICIE),
                               ("active",  "#1e293b")],
                  foreground=[("selected", self.COLOR_TEXTO),
                               ("active",  self.COLOR_TEXTO_MED)])

        style.configure("Modern.Treeview",
                        background=self.COLOR_EDITOR_BG,
                        foreground=self.COLOR_EDITOR_FG,
                        rowheight=28,
                        fieldbackground=self.COLOR_EDITOR_BG,
                        font=self.FUENTE_CODIGO,
                        borderwidth=0, relief=tk.FLAT)
        style.configure("Modern.Treeview.Heading",
                        background=self.COLOR_PANEL,
                        foreground=self.COLOR_TEXTO_MED,
                        font=("Segoe UI", 9, "bold"), relief=tk.FLAT)
        style.map("Modern.Treeview",
                  background=[("selected", "#312e81")],
                  foreground=[("selected", "white")])

    # ── LÓGICA DE ANÁLISIS ────────────────────────────────────────────
    def ejecutar_analisis(self):
        codigo = self.txt_entrada.get("1.0", tk.END).strip()
        if not codigo:
            messagebox.showwarning("Entrada vacía",
                                   "Por favor ingresa código o una expresión.")
            return

        self._actualizar_estado("⏳  Analizando...")

        self.tokens_actuales = self.lexico.analizar(codigo)
        contexto = self.lexico.detectar_contexto(codigo)
        self._mostrar_tokens(self.tokens_actuales)
        self._actualizar_indicador_contexto(contexto)

        es_valido, mensajes = self.sintactico.analizar(
            self.tokens_actuales, codigo)
        self._mostrar_resultado_sintactico(es_valido, mensajes)

        # ── Análisis Semántico ──
        sem_valido, sem_mensajes, tabla_sim = self.semantico.analizar(
            self.tokens_actuales, codigo)
        self._mostrar_resultado_semantico(sem_valido, sem_mensajes, tabla_sim)

        if contexto in ('expresion', 'mixto'):
            raiz, postfija, pasos_sy = self.constructor.construir(codigo)
            if raiz and not self.constructor.error:
                self.raiz_arbol      = raiz
                self.postfija_actual = postfija
                self._dibujar_arbol_canvas(raiz)
                self._mostrar_ascii_arbol(raiz)
                self._mostrar_recorridos(raiz)
                self._mostrar_procedimiento(raiz, postfija, pasos_sy)
                self.lbl_sin_arbol.place_forget()
                self.notebook.tab(3, state="normal")
                self.notebook.tab(4, state="normal")
            else:
                self._mostrar_error_arbol(
                    self.constructor.error or "Expresión no válida.")
        else:
            self._mostrar_aviso_arbol(
                "La entrada es código de programación.\n"
                "El árbol solo está disponible para expresiones matemáticas.")
            self._limpiar_recorridos()

        self._actualizar_estado(
            f"✅  Análisis completado  •  {len(self.tokens_actuales)} tokens"
            f"  •  Contexto: {contexto.upper()}")
        self.notebook.select(0)

    def _mostrar_tokens(self, tokens):
        for item in self.tabla_tokens.get_children():
            self.tabla_tokens.delete(item)

        colores = {
            'RESERVADA':      '#a78bfa',
            'IDENTIFICADOR':  '#60a5fa',
            'ENTERO':         '#34d399',
            'FLOTANTE':       '#34d399',
            'OPERADOR_ARIT':  '#fbbf24',
            'OPERADOR_REL':   '#fb923c',
            'OPERADOR_ASIG':  '#f472b6',
            'OPERADOR_ASIG_C':'#f472b6',
            'OPERADOR_LOG':   '#c084fc',
            'PARENTESIS_A':   '#22d3ee',
            'PARENTESIS_C':   '#22d3ee',
            'CORCHETE_A':     '#22d3ee',
            'CORCHETE_C':     '#22d3ee',
            'LLAVE_A':        '#22d3ee',
            'LLAVE_C':        '#22d3ee',
            'CADENA':         '#86efac',
            'COMENTARIO':     '#6b7280',
            'DOS_PUNTOS':     '#94a3b8',
            'COMA':           '#94a3b8',
            'DESCONOCIDO':    '#ef4444',
        }
        for i, token in enumerate(tokens, 1):
            self.tabla_tokens.insert(
                '', tk.END,
                values=(i, token['lexema'], token['tipo'],
                        token['linea'], token['columna']),
                tags=(token['tipo'],))

        for tipo, color in colores.items():
            self.tabla_tokens.tag_configure(tipo, foreground=color)

        if self.lbl_total_tokens:
            self.lbl_total_tokens.config(
                text=f" {len(tokens)} tokens ",
                bg=self.COLOR_PRIMARIO, fg="white")

    def _mostrar_resultado_sintactico(self, es_valido, mensajes):
        self.txt_sintactico.configure(state=tk.NORMAL)
        self.txt_sintactico.delete("1.0", tk.END)
        for mensaje in mensajes:
            if   mensaje.startswith("✅"):  tag = "ok"
            elif mensaje.startswith("❌"):  tag = "error"
            elif mensaje.startswith("⚠️"): tag = "advertencia"
            elif mensaje.startswith("─"):   tag = "titulo"
            else:                           tag = "info"
            self.txt_sintactico.insert(tk.END, mensaje + "\n", tag)
        self.txt_sintactico.configure(state=tk.DISABLED)

        if es_valido:
            self.lbl_estado_sint.config(
                text=" ✅  VÁLIDO ", bg=self.COLOR_EXITO, fg="#0a0e1a")
        else:
            self.lbl_estado_sint.config(
                text=" ❌  INVÁLIDO ", bg=self.COLOR_ERROR, fg="white")

    def _mostrar_resultado_semantico(self, es_valido, mensajes, tabla_sim):
        """Muestra los resultados del análisis semántico en su tab."""
        self.txt_semantico.configure(state=tk.NORMAL)
        self.txt_semantico.delete("1.0", tk.END)
        for mensaje in mensajes:
            if   mensaje.startswith("✅"):  tag = "ok"
            elif mensaje.startswith("❌"):  tag = "error"
            elif mensaje.startswith("⚠️"): tag = "advertencia"
            elif mensaje.startswith("─") or mensaje.startswith("═"): tag = "titulo"
            else:                           tag = "info"
            self.txt_semantico.insert(tk.END, mensaje + "\n", tag)
        self.txt_semantico.configure(state=tk.DISABLED)

        if es_valido:
            self.lbl_estado_sem.config(
                text=" ✅  SIN ERRORES ", bg=self.COLOR_EXITO, fg="#0a0e1a")
        else:
            self.lbl_estado_sem.config(
                text=" ❌  ERRORES ", bg=self.COLOR_ERROR, fg="white")

        # Llenar tabla de símbolos
        for item in self.tabla_simbolos_tv.get_children():
            self.tabla_simbolos_tv.delete(item)
        for nombre, info in tabla_sim.items():
            usada_txt = "Sí" if info.get('usada') else "No"
            valor_txt = str(info.get('valor', '—')) if info.get('valor') else "—"
            self.tabla_simbolos_tv.insert(
                '', tk.END,
                values=(nombre, info['tipo'], info['linea_decl'],
                        valor_txt, usada_txt))

    def _dibujar_arbol_canvas(self, raiz):
        self.canvas_arbol.delete("all")
        nodos_pos, aristas = self.visualizador.calcular_posiciones(raiz)
        if not nodos_pos:
            return

        padding_x, padding_y = 70, 70
        sep_x, sep_y = 90, 80
        pos_dict = {}
        for nodo, ix, depth in nodos_pos:
            x = padding_x + ix * sep_x
            y = padding_y + depth * sep_y
            pos_dict[id(nodo)] = (x, y)
            self.nodos_canvas[id(nodo)] = (x, y)

        max_x = max(x for x, y in pos_dict.values()) + padding_x
        max_y = max(y for x, y in pos_dict.values()) + padding_y
        self.canvas_arbol.configure(scrollregion=(0, 0, max_x + 70, max_y + 70))

        for id_padre, id_hijo in aristas:
            if id_padre in pos_dict and id_hijo in pos_dict:
                x1, y1 = pos_dict[id_padre]
                x2, y2 = pos_dict[id_hijo]
                self.canvas_arbol.create_line(
                    x1, y1 + 24, x2, y2 - 24,
                    fill="#0f172a", width=4, smooth=True)
                self.canvas_arbol.create_line(
                    x1, y1 + 24, x2, y2 - 24,
                    fill="#334155", width=2, smooth=True)

        r = 24
        for nodo, ix, depth in nodos_pos:
            x, y = pos_dict[id(nodo)]
            if nodo.es_hoja():
                c_bg = "#1e3a5f"; c_border = "#3b82f6"
                c_text = "#93c5fd"; c_glow = "#1d4ed8"
            else:
                c_bg = "#2e1065"; c_border = "#7c3aed"
                c_text = "#c4b5fd"; c_glow = "#5b21b6"

            self.canvas_arbol.create_oval(
                x-r-5, y-r-5, x+r+5, y+r+5,
                fill="", outline=c_glow, width=1)
            self.canvas_arbol.create_oval(
                x-r+4, y-r+4, x+r+4, y+r+4,
                fill="#050810", outline="")
            self.canvas_arbol.create_oval(
                x-r, y-r, x+r, y+r,
                fill=c_bg, outline=c_border, width=2)
            self.canvas_arbol.create_text(
                x, y, text=nodo.valor,
                fill=c_text, font=("Segoe UI", 11, "bold"))

    def _mostrar_ascii_arbol(self, raiz):
        ascii_art = self.visualizador.generar_ascii(raiz)
        self.txt_ascii_arbol.configure(state=tk.NORMAL)
        self.txt_ascii_arbol.delete("1.0", tk.END)
        header = ("  ┌──────────────────────────────────┐\n"
                  "  │   ÁRBOL DE EXPRESIONES (ASCII)   │\n"
                  "  └──────────────────────────────────┘\n\n")
        self.txt_ascii_arbol.insert(tk.END, header + ascii_art)
        self.txt_ascii_arbol.configure(state=tk.DISABLED)

    def _mostrar_recorridos(self, raiz):
        preorden  = self.recorridos.preorden(raiz)
        inorden   = self.recorridos.inorden(raiz)
        postorden = self.recorridos.postorden(raiz)
        for txt_widget, datos in [
            (self.txt_preorden,  preorden),
            (self.txt_inorden,   inorden),
            (self.txt_postorden, postorden)
        ]:
            txt_widget.configure(state=tk.NORMAL)
            txt_widget.delete("1.0", tk.END)
            txt_widget.insert("1.0", ' '.join(datos))
            txt_widget.configure(state=tk.DISABLED)

    def _mostrar_procedimiento(self, raiz, postfija, pasos_sy):
        pasos = self.agrupador.generar_pasos(raiz, postfija)
        self.txt_procedimiento.configure(state=tk.NORMAL)
        self.txt_procedimiento.delete("1.0", tk.END)

        self.txt_procedimiento.insert(
            tk.END,
            "\u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557\n"
            "\u2551        ALGORITMO SHUNTING-YARD (Infija\u2192Postfija)     \u2551\n"
            "\u255a\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255d\n\n",
            "titulo")
        for linea in pasos_sy:
            self.txt_procedimiento.insert(tk.END, linea + "\n")
        self.txt_procedimiento.insert(tk.END, "\n\n")

        for linea in pasos:
            if linea.startswith("Paso"):
                self.txt_procedimiento.insert(tk.END, linea + "\n", "paso")
            elif "Resultado" in linea:
                self.txt_procedimiento.insert(tk.END, linea + "\n", "resultado")
            elif linea.startswith("\u2554") or linea.startswith("\u255a") or linea.startswith("\u2551"):
                self.txt_procedimiento.insert(tk.END, linea + "\n", "titulo")
            else:
                self.txt_procedimiento.insert(tk.END, linea + "\n")
        self.txt_procedimiento.configure(state=tk.DISABLED)

    def _mostrar_error_arbol(self, mensaje):
        self.canvas_arbol.delete("all")
        self.lbl_sin_arbol.config(
            text=f"\u274c  Error al construir el \u00e1rbol:\n{mensaje}",
            fg=self.COLOR_ERROR)
        self.lbl_sin_arbol.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _mostrar_aviso_arbol(self, mensaje):
        self.canvas_arbol.delete("all")
        self.lbl_sin_arbol.config(text=f"\u2139\ufe0f  {mensaje}",
                                   fg=self.COLOR_TEXTO_DIM)
        self.lbl_sin_arbol.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _limpiar_recorridos(self):
        for txt in [self.txt_preorden, self.txt_inorden,
                    self.txt_postorden, self.txt_procedimiento]:
            txt.configure(state=tk.NORMAL)
            txt.delete("1.0", tk.END)
            txt.configure(state=tk.DISABLED)

    def _actualizar_contexto(self, evento=None):
        codigo = self.txt_entrada.get("1.0", tk.END).strip()
        if not codigo:
            self.lbl_contexto.config(text="\u2014", fg=self.COLOR_TEXTO_DIM)
            return
        contexto = self.lexico.detectar_contexto(codigo)
        config = {
            'codigo':    ("C\u00d3DIGO",    "#60a5fa"),
            'expresion': ("EXPRESI\u00d3N", self.COLOR_EXITO),
            'mixto':     ("MIXTO",          self.COLOR_ADVERTENCIA),
        }
        texto, color = config.get(contexto, ("\u2014", self.COLOR_TEXTO_DIM))
        self.lbl_contexto.config(text=texto, fg=color)

    def _actualizar_indicador_contexto(self, contexto):
        self._actualizar_contexto()

    def _actualizar_estado(self, mensaje):
        self.lbl_estado.config(text=f"  {mensaje}")
        self.ventana.update_idletasks()

    def _cambiar_vista_arbol(self):
        if self.modo_arbol.get() == "canvas":
            self.frame_ascii_arbol.pack_forget()
            self.frame_canvas_arbol.pack(fill=tk.BOTH, expand=True)
        else:
            self.frame_canvas_arbol.pack_forget()
            self.frame_ascii_arbol.pack(fill=tk.BOTH, expand=True)

    def _mostrar_ejemplos(self):
        win = tk.Toplevel(self.ventana)
        win.title("Ejemplos")
        win.geometry("580x620")
        win.configure(bg=self.COLOR_SUPERFICIE)
        win.resizable(False, False)
        win.grab_set()

        hdr = tk.Frame(win, bg=self.COLOR_PRIMARIO, height=50)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text="  \U0001f4cb  Ejemplos Predefinidos",
                 font=("Segoe UI", 12, "bold"),
                 bg=self.COLOR_PRIMARIO, fg="white").pack(
            side=tk.LEFT, padx=16, pady=12)

        # --- Scrollable frame ---
        canvas_ej = tk.Canvas(win, bg=self.COLOR_SUPERFICIE,
                               highlightthickness=0)
        scrollbar_ej = tk.Scrollbar(win, orient=tk.VERTICAL,
                                     command=canvas_ej.yview)
        lista_frame = tk.Frame(canvas_ej, bg=self.COLOR_SUPERFICIE)
        lista_frame.bind("<Configure>",
            lambda e: canvas_ej.configure(scrollregion=canvas_ej.bbox("all")))
        canvas_ej.create_window((0, 0), window=lista_frame, anchor="nw",
                                 width=548)
        canvas_ej.configure(yscrollcommand=scrollbar_ej.set)
        scrollbar_ej.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 8), pady=8)
        canvas_ej.pack(fill=tk.BOTH, expand=True, padx=(16, 0), pady=8)

        ejemplos = [
            # --- Expresiones ---
            ("\U0001f522  Expresi\u00f3n del curso",
             "(((A-B)/(C-D))*E)+((A+B)*C+D)"),
            ("\U0001f522  Simple",             "A+B*C-D"),
            ("\U0001f522  Potencia",           "A^2+2*A*B+B^2"),
            ("\U0001f522  Compleja",           "(A+B)*(C-D)/(E+F*G)"),
            # --- C\u00f3digo b\u00e1sico ---
            ("\U0001f4bb  if/print",           "if (x > 0):\n    print(x)"),
            ("\U0001f4bb  while",              "while (i < n):\n    i = i + 1"),
            ("\U0001f4bb  funci\u00f3n",            "def suma(a, b):\n    return a + b"),
            # --- Sem\u00e1ntico: Sin errores ---
            ("\U0001f9e0  Sem\u00e1ntico OK",
             "x = 10\ny = 20\nz = x + y\nif z > 0:\n    print(z)"),
            # --- Sem\u00e1ntico: Variable no declarada ---
            ("\u274c  Var no declarada",
             "x = 5\nresultado = x + y\nprint(resultado)"),
            # --- Sem\u00e1ntico: Divisi\u00f3n por cero ---
            ("\u274c  Divisi\u00f3n por cero",
             "x = 10\nresultado = x / 0\nprint(resultado)"),
            # --- Sem\u00e1ntico: Variable no usada ---
            ("\u26a0\ufe0f  Var no usada",
             "x = 10\ny = 20\nz = 30\nprint(x + y)"),
            # --- Sem\u00e1ntico: += sin declarar ---
            ("\u274c  += sin declarar",
             "x += 5\nprint(x)"),
            # --- Sem\u00e1ntico: Funci\u00f3n no definida ---
            ("\u26a0\ufe0f  Func no definida",
             "x = calcular(5, 3)\nprint(x)"),
            # --- Sem\u00e1ntico: Programa completo ---
            ("\U0001f31f  Programa completo",
             "# Programa de ejemplo\nimport math\n\ndef factorial(n):\n"
             "    if n <= 1:\n        return 1\n"
             "    return n * factorial(n - 1)\n\n"
             "x = 5\nresultado = factorial(x)\nprint(resultado)"),
        ]
        for texto, codigo in ejemplos:
            row = tk.Frame(lista_frame, bg=self.COLOR_PANEL,
                           highlightthickness=1,
                           highlightbackground=self.COLOR_BORDE)
            row.pack(fill=tk.X, pady=3)
            btn = tk.Button(
                row, text=texto,
                command=lambda c=codigo, w=win: self._cargar_ejemplo(c, w),
                bg=self.COLOR_PANEL, fg=self.COLOR_TEXTO_MED,
                font=("Segoe UI", 10), relief=tk.FLAT,
                padx=16, pady=8, anchor=tk.W, cursor="hand2",
                activebackground="#1e293b",
                activeforeground=self.COLOR_TEXTO)
            btn.pack(fill=tk.X)
            btn.bind("<Enter>",
                     lambda e, b=btn: b.configure(bg="#1e293b",
                                                   fg=self.COLOR_TEXTO))
            btn.bind("<Leave>",
                     lambda e, b=btn: b.configure(bg=self.COLOR_PANEL,
                                                   fg=self.COLOR_TEXTO_MED))

        close_frame = tk.Frame(win, bg=self.COLOR_SUPERFICIE)
        close_frame.pack(fill=tk.X, padx=16, pady=(0, 14))
        close_btn = self._crear_boton_moderno(
            close_frame, "\u2715  Cerrar", win.destroy,
            self.COLOR_PELIGRO, self.COLOR_PELIGRO_H)
        close_btn.pack(side=tk.RIGHT)

    def _cargar_ejemplo(self, codigo, ventana):
        ventana.destroy()
        self.txt_entrada.delete("1.0", tk.END)
        self.txt_entrada.insert("1.0", codigo)
        self._actualizar_contexto()

    def limpiar_todo(self):
        self.txt_entrada.delete("1.0", tk.END)
        for item in self.tabla_tokens.get_children():
            self.tabla_tokens.delete(item)
        if self.lbl_total_tokens:
            self.lbl_total_tokens.config(
                text=" 0 tokens ",
                bg=self.COLOR_ACENTO, fg=self.COLOR_TEXTO_DIM)

        self.txt_sintactico.configure(state=tk.NORMAL)
        self.txt_sintactico.delete("1.0", tk.END)
        self.txt_sintactico.configure(state=tk.DISABLED)
        self.lbl_estado_sint.config(
            text=" \u2014 ", bg=self.COLOR_ACENTO, fg=self.COLOR_TEXTO_DIM)

        self.txt_semantico.configure(state=tk.NORMAL)
        self.txt_semantico.delete("1.0", tk.END)
        self.txt_semantico.configure(state=tk.DISABLED)
        self.lbl_estado_sem.config(
            text=" — ", bg=self.COLOR_ACENTO, fg=self.COLOR_TEXTO_DIM)
        for item in self.tabla_simbolos_tv.get_children():
            self.tabla_simbolos_tv.delete(item)

        self.canvas_arbol.delete("all")
        self.txt_ascii_arbol.configure(state=tk.NORMAL)
        self.txt_ascii_arbol.delete("1.0", tk.END)
        self.txt_ascii_arbol.configure(state=tk.DISABLED)
        self._limpiar_recorridos()

        self.lbl_estado.config(text="  Listo  •  Panel limpiado.")
        self.lbl_contexto.config(text="\u2014", fg=self.COLOR_TEXTO_DIM)
        self.raiz_arbol      = None
        self.postfija_actual = []

        self.lbl_sin_arbol.config(
            text="Ingresa una expresi\u00f3n matem\u00e1tica\n"
                 "para generar el \u00e1rbol de expresiones.",
            fg=self.COLOR_TEXTO_DIM)
        self.lbl_sin_arbol.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def iniciar(self):
        self.ventana.update_idletasks()
        w  = self.ventana.winfo_width()
        h  = self.ventana.winfo_height()
        sw = self.ventana.winfo_screenwidth()
        sh = self.ventana.winfo_screenheight()
        self.ventana.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")
        self.ventana.mainloop()


# =============================================================================
#  PUNTO DE ENTRADA
# =============================================================================

if __name__ == "__main__":
    app = AplicacionCompilador()
    app.iniciar()
