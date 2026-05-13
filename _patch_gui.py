"""
Script de parcheo: reemplaza el Módulo 7 (GUI) con el diseño moderno.
Ejecutar una sola vez desde la carpeta del proyecto.
"""
import os

SRC = os.path.join(os.path.dirname(__file__), "compilador_gui.py")

# ── Nuevo módulo 7 completo ──────────────────────────────────────────────────
NUEVO_MODULO_7 = r'''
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
                self.notebook.tab(2, state="normal")
                self.notebook.tab(3, state="normal")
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
            'PARENTESIS_A':   '#22d3ee',
            'PARENTESIS_C':   '#22d3ee',
            'CADENA':         '#86efac',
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
        win.geometry("520x420")
        win.configure(bg=self.COLOR_SUPERFICIE)
        win.resizable(False, False)
        win.grab_set()

        hdr = tk.Frame(win, bg=self.COLOR_PRIMARIO, height=50)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text="  📋  Ejemplos Predefinidos",
                 font=("Segoe UI", 12, "bold"),
                 bg=self.COLOR_PRIMARIO, fg="white").pack(
            side=tk.LEFT, padx=16, pady=12)

        lista_frame = tk.Frame(win, bg=self.COLOR_SUPERFICIE)
        lista_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        ejemplos = [
            ("🔢  Expresión del curso",
             "(((A-B)/(C-D))*E)+((A+B)*C+D)"),
            ("🔢  Simple",             "A+B*C-D"),
            ("🔢  Potencia",           "A^2+2*A*B+B^2"),
            ("🔢  Compleja",           "(A+B)*(C-D)/(E+F*G)"),
            ("💻  if/print",           "if (x > 0):\n    print(x)"),
            ("💻  while",              "while (i < n):\n    i = i + 1"),
            ("💻  función",            "def suma(a, b):\n    return a + b"),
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
'''

# Leer archivo original
with open(SRC, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Mantener solo las líneas 0-635 (modulos 1-6) y descartar el resto
keep_lines = lines[:635]   # indices 0..634 → lineas 1..635

new_content = ''.join(keep_lines) + NUEVO_MODULO_7

with open(SRC, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("✅ Módulo 7 reemplazado exitosamente.")
print(f"   Líneas conservadas (módulos 1-6): {len(keep_lines)}")
print(f"   Nuevo total de caracteres: {len(new_content)}")
