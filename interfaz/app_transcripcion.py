"""
APLICACIÓN DE ESCRITORIO PARA TRANSCRIPCIÓN PALEOGRÁFICA
Sistema de transcripción automática de manuscritos coloniales
Interfaz gráfica con Tkinter para Windows
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk
import os
import sys
from pathlib import Path
from datetime import datetime

# Agregar paths del proyecto
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from interfaz.database.db_manager import DatabaseManager
from interfaz.utils.segmentador import SegmentadorLineas
from interfaz.utils.transcriptor import TranscriptorHTR
import cv2
import numpy as np


class AplicacionTranscripcion:
    """Aplicación principal de transcripción paleográfica"""

    def __init__(self, root):
        self.root = root
        self.root.title("📜 Sistema de Transcripción Paleográfica - IA")
        self.root.geometry("1600x950")

        # Configurar tema moderno
        self.root.configure(bg="#1a1a2e")

        # Inicializar base de datos
        self.db = DatabaseManager()

        # Inicializar segmentador y transcriptor
        self.segmentador = SegmentadorLineas(img_height=64, img_width=512)
        self.transcriptor = TranscriptorHTR()

        # Variables
        self.documento_actual = None
        self.lineas_actuales = []
        self.linea_seleccionada = None
        self.imagen_actual = None
        self.imagen_original = None  # Guardar imagen original para reset
        self.zoom_level = 1.0  # Nivel de zoom actual

        # Configurar estilo
        self.configurar_estilo()

        # Crear interfaz
        self.crear_interfaz()

        # Cargar datos iniciales
        self.actualizar_lista_documentos()
        self.actualizar_estadisticas()

    def configurar_estilo(self):
        """Configurar estilos de la interfaz - Tema moderno oscuro"""
        style = ttk.Style()
        style.theme_use('clam')

        # Paleta de colores histórica/vintage (época colonial)
        self.color_bg_principal = "#2b1f1a"      # Café oscuro (cuero viejo)
        self.color_bg_secundario = "#3d2e27"     # Café medio (pergamino viejo)
        self.color_bg_card = "#4a3a30"           # Café claro (papel antiguo)
        self.color_acento = "#c9a961"            # Dorado antiguo (tinta dorada)
        self.color_acento2 = "#d4a574"           # Beige dorado (papel envejecido)
        self.color_exito = "#8b9a7a"             # Verde oliva suave
        self.color_advertencia = "#d8a561"       # Ocre/mostaza
        self.color_texto = "#f5ead6"             # Crema/pergamino
        self.color_texto_secundario = "#c4b5a0"  # Beige grisáceo

        # Estilos de título
        style.configure("Title.TLabel",
                       font=("Segoe UI", 28, "bold"),
                       foreground=self.color_acento2,
                       background=self.color_bg_principal)

        style.configure("Subtitle.TLabel",
                       font=("Segoe UI", 11),
                       foreground=self.color_texto_secundario,
                       background=self.color_bg_principal)

        # Estilos de botones modernos
        style.configure("Primary.TButton",
                       font=("Segoe UI", 10, "bold"),
                       padding=12,
                       relief="flat")

        style.map("Primary.TButton",
                 background=[('active', self.color_acento)],
                 foreground=[('active', 'white')])

        style.configure("Success.TButton",
                       font=("Segoe UI", 10, "bold"),
                       padding=12,
                       relief="flat")

        style.configure("Accent.TButton",
                       font=("Segoe UI", 9, "bold"),
                       padding=8,
                       relief="flat")

        # Frames con colores
        style.configure("Card.TFrame",
                       background=self.color_bg_card,
                       relief="flat",
                       borderwidth=0)

        style.configure("Panel.TFrame",
                       background=self.color_bg_secundario,
                       relief="flat",
                       borderwidth=0)

        # Labels
        style.configure("CardTitle.TLabel",
                       font=("Segoe UI", 12, "bold"),
                       foreground=self.color_texto,
                       background=self.color_bg_card)

        style.configure("Info.TLabel",
                       font=("Segoe UI", 10),
                       foreground=self.color_texto_secundario,
                       background=self.color_bg_secundario)

        # Estadísticas
        style.configure("StatValue.TLabel",
                       font=("Segoe UI", 24, "bold"),
                       foreground=self.color_acento2,
                       background=self.color_bg_card)

        style.configure("StatLabel.TLabel",
                       font=("Segoe UI", 9),
                       foreground=self.color_texto_secundario,
                       background=self.color_bg_card)

        # LabelFrame
        style.configure("TLabelframe",
                       background=self.color_bg_secundario,
                       foreground=self.color_texto,
                       borderwidth=2,
                       relief="flat")

        style.configure("TLabelframe.Label",
                       font=("Segoe UI", 11, "bold"),
                       foreground=self.color_acento2,
                       background=self.color_bg_secundario)

    def crear_interfaz(self):
        """Crear la interfaz principal"""
        # Frame principal con fondo oscuro - usando PACK para todo
        main_frame = tk.Frame(self.root, bg=self.color_bg_principal, padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header con gradiente visual
        header_frame = tk.Frame(main_frame, bg=self.color_bg_principal, height=100)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        # Título con estilo moderno
        title_label = ttk.Label(header_frame,
                               text="📜 Sistema de Transcripción Paleográfica",
                               style="Title.TLabel")
        title_label.pack(pady=(5, 0))

        subtitle_label = ttk.Label(header_frame,
                                   text="Manuscritos coloniales siglo XVIII • Deep Learning HTR",
                                   style="Subtitle.TLabel")
        subtitle_label.pack(pady=(5, 10))

        # Frame para los 3 paneles principales (horizontal)
        panels_frame = tk.Frame(main_frame, bg=self.color_bg_principal)
        panels_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Panel izquierdo - Lista de documentos
        self.crear_panel_documentos(panels_frame)

        # Panel central - Visualización de imagen
        self.crear_panel_visualizacion(panels_frame)

        # Panel derecho - Transcripción y controles
        self.crear_panel_transcripcion(panels_frame)

        # Panel inferior - Estadísticas
        self.crear_panel_estadisticas(main_frame)

    def crear_panel_documentos(self, parent):
        """Crear panel izquierdo con lista de documentos - Diseño moderno"""
        panel = tk.Frame(parent, bg=self.color_bg_secundario, relief=tk.FLAT, bd=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 4))

        # Título del panel
        title_frame = tk.Frame(panel, bg=self.color_bg_card, height=45)
        title_frame.pack(fill=tk.X, padx=0, pady=0)

        tk.Label(title_frame,
                text="📁 MIS DOCUMENTOS",
                font=("Segoe UI", 11, "bold"),
                fg=self.color_acento2,
                bg=self.color_bg_card).pack(side=tk.LEFT, padx=15, pady=12)

        # Contenido del panel
        content_frame = tk.Frame(panel, bg=self.color_bg_secundario)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Botones con diseño moderno
        btn_cargar = tk.Button(content_frame,
                              text="➕  CARGAR DOCUMENTO",
                              command=self.cargar_documento,
                              font=("Segoe UI", 10, "bold"),
                              bg=self.color_acento,
                              fg="white",
                              activebackground=self.color_acento2,
                              activeforeground="white",
                              relief=tk.FLAT,
                              cursor="hand2",
                              padx=20,
                              pady=12)
        btn_cargar.pack(fill=tk.X, pady=(0, 8))

        btn_camara = tk.Button(content_frame,
                              text="📷  ESCANEAR CON CÁMARA",
                              command=self.escanear_con_camara,
                              font=("Segoe UI", 10, "bold"),
                              bg=self.color_exito,
                              fg=self.color_bg_principal,
                              activebackground=self.color_acento2,
                              activeforeground="white",
                              relief=tk.FLAT,
                              cursor="hand2",
                              padx=20,
                              pady=12)
        btn_camara.pack(fill=tk.X, pady=(0, 8))

        btn_actualizar = tk.Button(content_frame,
                                   text="🔄  ACTUALIZAR",
                                   command=self.actualizar_lista_documentos,
                                   font=("Segoe UI", 9),
                                   bg=self.color_bg_card,
                                   fg=self.color_texto,
                                   activebackground=self.color_acento2,
                                   activeforeground="white",
                                   relief=tk.FLAT,
                                   cursor="hand2",
                                   padx=20,
                                   pady=10)
        btn_actualizar.pack(fill=tk.X, pady=(0, 12))

        # Lista de documentos con scroll
        list_frame = tk.Frame(content_frame, bg=self.color_bg_card)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame, bg=self.color_bg_card)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.lista_documentos = tk.Listbox(list_frame,
                                           yscrollcommand=scrollbar.set,
                                           font=("Segoe UI", 9),
                                           bg=self.color_bg_card,
                                           fg=self.color_texto,
                                           selectbackground=self.color_acento,
                                           selectforeground="white",
                                           relief=tk.FLAT,
                                           highlightthickness=0,
                                           activestyle='none')
        self.lista_documentos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.lista_documentos.yview)

        self.lista_documentos.bind('<<ListboxSelect>>', self.seleccionar_documento)

    def crear_panel_visualizacion(self, parent):
        """Crear panel central para visualización de imágenes - Diseño moderno"""
        panel = tk.Frame(parent, bg=self.color_bg_secundario, relief=tk.FLAT, bd=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4)

        # Título del panel
        title_frame = tk.Frame(panel, bg=self.color_bg_card, height=45)
        title_frame.pack(fill=tk.X, padx=0, pady=0)

        tk.Label(title_frame,
                text="🖼️ VISUALIZACIÓN",
                font=("Segoe UI", 11, "bold"),
                fg=self.color_acento2,
                bg=self.color_bg_card).pack(side=tk.LEFT, padx=15, pady=12)

        # Info de la imagen
        self.info_imagen = tk.Label(title_frame,
                                   text="📏 Sin imagen",
                                   font=("Segoe UI", 9),
                                   fg=self.color_texto_secundario,
                                   bg=self.color_bg_card)
        self.info_imagen.pack(side=tk.RIGHT, padx=15)

        # Contenido del panel
        content_frame = tk.Frame(panel, bg=self.color_bg_secundario)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Canvas para mostrar imagen con borde
        canvas_container = tk.Frame(content_frame, bg=self.color_bg_card, relief=tk.FLAT, bd=3)
        canvas_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.canvas = tk.Canvas(canvas_container,
                               bg="#352820",  # Café muy oscuro para el canvas
                               cursor="crosshair",
                               highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # Barra de herramientas moderna
        toolbar = tk.Frame(content_frame, bg=self.color_bg_secundario)
        toolbar.pack(fill=tk.X)

        # Botones de zoom con diseño moderno
        tk.Button(toolbar,
                 text="🔍+",
                 command=lambda: self.zoom(1.2),
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_bg_card,
                 fg=self.color_texto,
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 width=8,
                 pady=8).pack(side=tk.LEFT, padx=2)

        tk.Button(toolbar,
                 text="��-",
                 command=lambda: self.zoom(0.8),
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_bg_card,
                 fg=self.color_texto,
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 width=8,
                 pady=8).pack(side=tk.LEFT, padx=2)

        tk.Button(toolbar,
                 text="↺ Reset",
                 command=self.reset_zoom,
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_bg_card,
                 fg=self.color_texto,
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 width=8,
                 pady=8).pack(side=tk.LEFT, padx=2)

        # Botones de procesamiento
        tk.Button(toolbar,
                 text="✂️ SEGMENTAR",
                 command=self.segmentar_lineas,
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_exito,
                 fg=self.color_bg_principal,
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 padx=15,
                 pady=8).pack(side=tk.RIGHT, padx=2)

        tk.Button(toolbar,
                 text="🤖 TRANSCRIBIR IA",
                 command=self.transcribir_documento,
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_acento,
                 fg="white",
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 padx=15,
                 pady=8).pack(side=tk.RIGHT, padx=2)

    def crear_panel_transcripcion(self, parent):
        """Crear panel derecho con transcripción y controles - Diseño moderno"""
        panel = tk.Frame(parent, bg=self.color_bg_secundario, relief=tk.FLAT, bd=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0))

        # Título del panel
        title_frame = tk.Frame(panel, bg=self.color_bg_card, height=45)
        title_frame.pack(fill=tk.X, padx=0, pady=0)

        tk.Label(title_frame,
                text="✍️ EDITOR DE TRANSCRIPCIONES",
                font=("Segoe UI", 11, "bold"),
                fg=self.color_acento2,
                bg=self.color_bg_card).pack(side=tk.LEFT, padx=15, pady=12)

        # Contenido del panel
        content_frame = tk.Frame(panel, bg=self.color_bg_secundario)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Información del documento
        info_container = tk.Frame(content_frame, bg=self.color_bg_card, relief=tk.FLAT)
        info_container.pack(fill=tk.X, pady=(0, 10))

        self.info_doc = tk.Label(info_container,
                                text="📄 Ningún documento seleccionado",
                                font=("Segoe UI", 9),
                                fg=self.color_texto_secundario,
                                bg=self.color_bg_card,
                                wraplength=280,
                                justify=tk.LEFT)
        self.info_doc.pack(padx=12, pady=10)

        # Lista de líneas
        tk.Label(content_frame,
                text="LÍNEAS DETECTADAS",
                font=("Segoe UI", 9, "bold"),
                fg=self.color_texto_secundario,
                bg=self.color_bg_secundario).pack(anchor=tk.W, pady=(0, 5))

        list_frame = tk.Frame(content_frame, bg=self.color_bg_card)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        scrollbar = tk.Scrollbar(list_frame, bg=self.color_bg_card)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.lista_lineas = tk.Listbox(list_frame,
                                       yscrollcommand=scrollbar.set,
                                       font=("Segoe UI", 9),
                                       bg=self.color_bg_card,
                                       fg=self.color_texto,
                                       selectbackground=self.color_acento,
                                       selectforeground="white",
                                       relief=tk.FLAT,
                                       highlightthickness=0,
                                       height=8)
        self.lista_lineas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.lista_lineas.yview)

        self.lista_lineas.bind('<<ListboxSelect>>', self.seleccionar_linea)

        # Área de transcripción
        tk.Label(content_frame,
                text="TEXTO TRANSCRITO",
                font=("Segoe UI", 9, "bold"),
                fg=self.color_texto_secundario,
                bg=self.color_bg_secundario).pack(anchor=tk.W, pady=(0, 5))

        text_container = tk.Frame(content_frame, bg=self.color_bg_card, relief=tk.FLAT)
        text_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.texto_transcripcion = scrolledtext.ScrolledText(text_container,
                                                             height=6,
                                                             font=("Consolas", 10),
                                                             bg=self.color_bg_card,
                                                             fg=self.color_texto,
                                                             insertbackground=self.color_acento2,
                                                             selectbackground=self.color_acento,
                                                             wrap=tk.WORD,
                                                             relief=tk.FLAT,
                                                             padx=10,
                                                             pady=10)
        self.texto_transcripcion.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        # Botones de edición
        tk.Button(content_frame,
                 text="💾 GUARDAR",
                 command=self.guardar_transcripcion,
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_exito,
                 fg=self.color_bg_principal,
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 pady=10).pack(fill=tk.X, pady=(0, 5))

        tk.Button(content_frame,
                 text="✔️ MARCAR REVISADO",
                 command=self.marcar_revisado,
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_bg_card,
                 fg=self.color_texto,
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 pady=10).pack(fill=tk.X, pady=(0, 5))

        tk.Button(content_frame,
                 text="📤 EXPORTAR RESULTADOS",
                 command=self.exportar_resultados,
                 font=("Segoe UI", 9, "bold"),
                 bg=self.color_acento,
                 fg="white",
                 activebackground=self.color_acento2,
                 relief=tk.FLAT,
                 cursor="hand2",
                 pady=10).pack(fill=tk.X)

    def crear_panel_estadisticas(self, parent):
        """Crear panel inferior con estadísticas - Diseño moderno"""
        panel = tk.Frame(parent, bg=self.color_bg_principal)
        panel.pack(fill=tk.X, pady=(0, 0))

        # Frame para las tarjetas de estadísticas
        stats_frame = tk.Frame(panel, bg=self.color_bg_principal)
        stats_frame.pack(fill=tk.X, padx=0)

        # Tarjetas de estadísticas modernas
        self.stat_documentos = self.crear_tarjeta_stat(stats_frame, "📚 DOCUMENTOS", "0", self.color_acento2)
        self.stat_lineas = self.crear_tarjeta_stat(stats_frame, "📊 LÍNEAS", "0", self.color_acento)
        self.stat_transcritas = self.crear_tarjeta_stat(stats_frame, "✍️ TRANSCRITAS", "0", self.color_exito)
        self.stat_revisadas = self.crear_tarjeta_stat(stats_frame, "✔️ REVISADAS", "0", self.color_advertencia)
        self.stat_precision = self.crear_tarjeta_stat(stats_frame, "🎯 PRECISIÓN EST.", "0%", self.color_acento2)

        # Barra de estado al fondo
        self.crear_barra_estado(parent)

    def crear_tarjeta_stat(self, parent, titulo, valor, color_acento):
        """Crear tarjeta de estadística moderna con diseño de card"""
        card = tk.Frame(parent, bg=self.color_bg_card, relief=tk.FLAT, bd=0)
        card.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)

        # Título
        tk.Label(card,
                text=titulo,
                font=("Segoe UI", 9, "bold"),
                fg=self.color_texto_secundario,
                bg=self.color_bg_card).pack(pady=(12, 5))

        # Valor con color de acento
        label_valor = tk.Label(card,
                             text=valor,
                             font=("Segoe UI", 22, "bold"),
                             fg=color_acento,
                             bg=self.color_bg_card)
        label_valor.pack(pady=(0, 12))

        return label_valor

    def crear_barra_estado(self, parent):
        """Crear barra de estado moderna en la parte inferior"""
        status_bar = tk.Frame(parent, bg=self.color_bg_card, height=35)
        status_bar.pack(fill=tk.X, pady=(10, 0))

        # Variable de estado
        self.status_var = tk.StringVar(value="✨ Listo para trabajar")

        # Label de estado con icono
        self.status_label = tk.Label(status_bar,
                                     textvariable=self.status_var,
                                     font=("Segoe UI", 9),
                                     fg=self.color_texto,
                                     bg=self.color_bg_card,
                                     anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=15, pady=7)

        # Botón de salir en la derecha
        btn_salir = tk.Button(status_bar,
                             text="🚪 SALIR",
                             command=self.salir_aplicacion,
                             font=("Segoe UI", 9, "bold"),
                             bg=self.color_bg_principal,
                             fg=self.color_texto,
                             activebackground=self.color_advertencia,
                             activeforeground="white",
                             relief=tk.FLAT,
                             cursor="hand2",
                             padx=15,
                             pady=5)
        btn_salir.pack(side=tk.RIGHT, padx=10, pady=5)

        # Versión en la derecha
        tk.Label(status_bar,
                text="v1.0.0 • Deep Learning HTR",
                font=("Segoe UI", 8),
                fg=self.color_texto_secundario,
                bg=self.color_bg_card).pack(side=tk.RIGHT, padx=15, pady=7)

    # ==================== FUNCIONALIDADES ====================

    def cargar_documento(self):
        """Cargar un nuevo documento (JPG, PNG, PDF)"""
        filetypes = [
            ("Imágenes", "*.jpg *.jpeg *.png"),
            ("PDF", "*.pdf"),
            ("Todos los archivos", "*.*")
        ]

        archivo = filedialog.askopenfilename(
            title="Seleccionar documento",
            filetypes=filetypes
        )

        if not archivo:
            return

        try:
            # Obtener información del archivo
            nombre = os.path.basename(archivo)
            tipo = os.path.splitext(archivo)[1][1:].upper()

            # Agregar a la base de datos
            doc_id = self.db.agregar_documento(nombre, archivo, tipo)

            messagebox.showinfo("Éxito",
                              f"Documento '{nombre}' cargado correctamente.\n"
                              f"ID: {doc_id}")

            # Actualizar lista
            self.actualizar_lista_documentos()
            self.actualizar_estadisticas()

        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar documento:\n{str(e)}")

    def detectar_camaras_disponibles(self):
        """Detectar todas las cámaras disponibles en el sistema"""
        camaras_disponibles = []

        # Probar hasta 10 índices de cámara (suficiente para la mayoría de casos)
        for i in range(10):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                # Obtener información de la cámara
                ret, frame = cap.read()
                if ret:
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    camaras_disponibles.append({
                        'indice': i,
                        'nombre': f"Cámara {i}",
                        'resolucion': f"{width}x{height}"
                    })
                cap.release()

        return camaras_disponibles

    def escanear_con_camara(self):
        """Escanear documento usando cámara web con selección de cámara"""
        try:
            # Detectar cámaras disponibles
            camaras = self.detectar_camaras_disponibles()

            if not camaras:
                messagebox.showerror("Error",
                    "No se detectaron cámaras conectadas.\n\n"
                    "Verifica que:\n"
                    "• La cámara esté conectada\n"
                    "• Los drivers estén instalados\n"
                    "• No esté siendo usada por otra aplicación")
                return

            # Si hay más de una cámara, permitir selección
            camara_seleccionada = 0
            if len(camaras) > 1:
                # Crear ventana de selección
                ventana_seleccion = tk.Toplevel(self.root)
                ventana_seleccion.title("Seleccionar Cámara")
                ventana_seleccion.geometry("400x300")
                ventana_seleccion.configure(bg=self.color_bg_secundario)
                ventana_seleccion.transient(self.root)
                ventana_seleccion.grab_set()

                # Título
                tk.Label(ventana_seleccion,
                        text="📹 Selecciona una cámara",
                        font=("Segoe UI", 14, "bold"),
                        fg=self.color_acento2,
                        bg=self.color_bg_secundario).pack(pady=15)

                # Frame para lista de cámaras
                lista_frame = tk.Frame(ventana_seleccion, bg=self.color_bg_secundario)
                lista_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

                # Variable para guardar selección
                seleccion = tk.IntVar(value=0)

                # Crear botones radio para cada cámara
                for cam in camaras:
                    frame_cam = tk.Frame(lista_frame, bg=self.color_bg_card, relief=tk.RAISED, bd=1)
                    frame_cam.pack(fill=tk.X, pady=5, padx=10)

                    rb = tk.Radiobutton(frame_cam,
                                       text=f"  {cam['nombre']} - {cam['resolucion']}",
                                       variable=seleccion,
                                       value=cam['indice'],
                                       font=("Segoe UI", 11),
                                       fg=self.color_texto,
                                       bg=self.color_bg_card,
                                       selectcolor=self.color_bg_secundario,
                                       activebackground=self.color_bg_card,
                                       activeforeground=self.color_acento2)
                    rb.pack(anchor=tk.W, pady=8, padx=10)

                # Botón de confirmación
                def confirmar():
                    nonlocal camara_seleccionada
                    camara_seleccionada = seleccion.get()
                    ventana_seleccion.destroy()

                btn_confirmar = tk.Button(ventana_seleccion,
                                         text="✓ USAR ESTA CÁMARA",
                                         command=confirmar,
                                         font=("Segoe UI", 10, "bold"),
                                         bg=self.color_exito,
                                         fg="white",
                                         relief=tk.FLAT,
                                         padx=20,
                                         pady=10,
                                         cursor="hand2")
                btn_confirmar.pack(pady=15)

                # Esperar a que se cierre la ventana
                self.root.wait_window(ventana_seleccion)

            # Crear ventana de captura
            ventana_camara = tk.Toplevel(self.root)
            ventana_camara.title(f"📷 Escanear con Cámara {camara_seleccionada}")
            ventana_camara.geometry("900x750")
            ventana_camara.configure(bg=self.color_bg_principal)

            # Frame para la cámara
            cam_frame = tk.Frame(ventana_camara, bg=self.color_bg_secundario, relief=tk.FLAT, bd=2)
            cam_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

            # Título
            info_camara = next((c for c in camaras if c['indice'] == camara_seleccionada), camaras[0])
            tk.Label(cam_frame,
                    text=f"📷 CAPTURA DE DOCUMENTO - {info_camara['nombre']} ({info_camara['resolucion']})",
                    font=("Segoe UI", 14, "bold"),
                    fg=self.color_acento2,
                    bg=self.color_bg_secundario).pack(pady=15)

            # Canvas para mostrar video
            video_canvas = tk.Canvas(cam_frame, bg=self.color_bg_card, width=800, height=500)
            video_canvas.pack(padx=20, pady=(0, 15))

            # Instrucciones
            instrucciones = tk.Label(cam_frame,
                                    text="Coloca el documento frente a la cámara y presiona 'Capturar'",
                                    font=("Segoe UI", 10),
                                    fg=self.color_texto_secundario,
                                    bg=self.color_bg_secundario)
            instrucciones.pack(pady=5)

            # Frame para botones
            buttons_frame = tk.Frame(cam_frame, bg=self.color_bg_secundario)
            buttons_frame.pack(pady=15)

            # Variable para controlar captura
            captura_realizada = [False]
            imagen_capturada = [None]

            # Inicializar cámara seleccionada
            cap = cv2.VideoCapture(camara_seleccionada)

            if not cap.isOpened():
                messagebox.showerror("Error", "No se pudo acceder a la cámara.\n"
                                            "Verifica que esté conectada y no esté en uso.")
                ventana_camara.destroy()
                return

            def actualizar_video():
                """Actualizar frame del video"""
                if captura_realizada[0]:
                    return

                ret, frame = cap.read()
                if ret:
                    # Redimensionar para ajustar al canvas
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    height, width = frame_rgb.shape[:2]

                    # Escalar manteniendo aspect ratio
                    max_width, max_height = 780, 480
                    scale = min(max_width/width, max_height/height)
                    new_width = int(width * scale)
                    new_height = int(height * scale)

                    frame_resized = cv2.resize(frame_rgb, (new_width, new_height))

                    # Convertir a PhotoImage
                    img = Image.fromarray(frame_resized)
                    photo = ImageTk.PhotoImage(img)

                    # Actualizar canvas
                    video_canvas.delete("all")
                    x = (800 - new_width) // 2
                    y = (500 - new_height) // 2
                    video_canvas.create_image(x, y, image=photo, anchor=tk.NW)
                    video_canvas.photo = photo

                # Continuar actualizando
                if not captura_realizada[0]:
                    ventana_camara.after(30, actualizar_video)

            def capturar_imagen():
                """Capturar imagen de la cámara"""
                ret, frame = cap.read()
                if ret:
                    captura_realizada[0] = True
                    imagen_capturada[0] = frame

                    # Mostrar mensaje
                    instrucciones.config(text="✅ Imagen capturada! Guardando...")

                    # Guardar imagen
                    guardar_captura()

            def guardar_captura():
                """Guardar imagen capturada"""
                try:
                    # Crear carpeta para capturas
                    capturas_dir = Path("interfaz/temp/capturas")
                    capturas_dir.mkdir(parents=True, exist_ok=True)

                    # Generar nombre con timestamp
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    nombre_archivo = f"captura_{timestamp}.jpg"
                    ruta_archivo = capturas_dir / nombre_archivo

                    # Guardar imagen
                    cv2.imwrite(str(ruta_archivo), imagen_capturada[0])

                    # Agregar a la base de datos
                    doc_id = self.db.agregar_documento(nombre_archivo, str(ruta_archivo), "JPG")

                    # Cerrar ventana y liberar cámara
                    cap.release()
                    ventana_camara.destroy()

                    # Actualizar lista
                    self.actualizar_lista_documentos()
                    self.actualizar_estadisticas()

                    messagebox.showinfo("Éxito",
                                      f"Documento escaneado correctamente.\n"
                                      f"Archivo: {nombre_archivo}\n"
                                      f"ID: {doc_id}")

                except Exception as e:
                    messagebox.showerror("Error", f"Error al guardar captura:\n{str(e)}")

            def cancelar():
                """Cancelar captura"""
                captura_realizada[0] = True
                cap.release()
                ventana_camara.destroy()

            # Botones
            btn_capturar = tk.Button(buttons_frame,
                                    text="📸 CAPTURAR",
                                    command=capturar_imagen,
                                    font=("Segoe UI", 11, "bold"),
                                    bg=self.color_acento,
                                    fg="white",
                                    activebackground=self.color_acento2,
                                    relief=tk.FLAT,
                                    cursor="hand2",
                                    padx=30,
                                    pady=12)
            btn_capturar.pack(side=tk.LEFT, padx=10)

            btn_cancelar = tk.Button(buttons_frame,
                                    text="❌ CANCELAR",
                                    command=cancelar,
                                    font=("Segoe UI", 11, "bold"),
                                    bg=self.color_bg_card,
                                    fg=self.color_texto,
                                    activebackground=self.color_acento2,
                                    relief=tk.FLAT,
                                    cursor="hand2",
                                    padx=30,
                                    pady=12)
            btn_cancelar.pack(side=tk.LEFT, padx=10)

            # Manejar cierre de ventana
            def on_closing():
                captura_realizada[0] = True
                cap.release()
                ventana_camara.destroy()

            ventana_camara.protocol("WM_DELETE_WINDOW", on_closing)

            # Iniciar actualización de video
            actualizar_video()

        except Exception as e:
            messagebox.showerror("Error", f"Error al abrir cámara:\n{str(e)}")
            import traceback
            traceback.print_exc()

    def actualizar_lista_documentos(self):
        """Actualizar lista de documentos"""
        self.lista_documentos.delete(0, tk.END)

        documentos = self.db.obtener_documentos()

        for doc in documentos:
            # doc = (id, nombre, ruta, tipo, fecha, estado, num_lineas, num_transcritas)
            doc_id, nombre, ruta, tipo, fecha, estado, num_lineas, num_transcritas = doc
            texto = f"{nombre} [{tipo}] - {num_transcritas}/{num_lineas} líneas"
            self.lista_documentos.insert(tk.END, texto)

        # Guardar referencias
        self.documentos_lista = documentos

    def seleccionar_documento(self, event):
        """Seleccionar un documento de la lista"""
        selection = self.lista_documentos.curselection()
        if not selection:
            return

        idx = selection[0]
        doc = self.documentos_lista[idx]
        # doc = (id, nombre, ruta, tipo, fecha, estado, num_lineas, num_transcritas)

        self.documento_actual = {
            'id': doc[0],
            'nombre': doc[1],
            'ruta': doc[2],  # Ruta ya está en la tupla
            'tipo': doc[3]
        }

        # Actualizar info con diseño moderno
        info_text = f"📄 {doc[1]}\n"
        info_text += f"📁 Tipo: {doc[3]}\n"
        info_text += f"📊 Líneas: {doc[7]}/{doc[6]}"
        self.info_doc.config(text=info_text)

        # Cargar imagen
        self.cargar_imagen_documento()

        # Cargar líneas
        self.cargar_lineas_documento()

    def cargar_imagen_documento(self):
        """Cargar y mostrar imagen del documento"""
        if not self.documento_actual:
            return

        try:
            ruta = self.documento_actual['ruta']
            tipo = self.documento_actual['tipo'].lower()

            # Manejar PDFs
            if tipo == 'pdf':
                self.cargar_pdf(ruta)
                return

            # Leer imagen
            img = cv2.imread(ruta)
            if img is None:
                messagebox.showerror("Error", "No se pudo cargar la imagen")
                return

            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            self.imagen_original = Image.fromarray(img)  # Guardar original
            self.imagen_actual = self.imagen_original.copy()
            self.zoom_level = 1.0

            # Mostrar en canvas
            self.mostrar_imagen()

            self.info_imagen.config(text=f"📏 {img.shape[1]}x{img.shape[0]} px • Zoom: 100%")

        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar imagen:\n{str(e)}")

    def cargar_pdf(self, ruta):
        """Cargar PDF y convertir a imagen"""
        try:
            # Intentar importar pdf2image
            try:
                from pdf2image import convert_from_path
            except ImportError:
                messagebox.showerror(
                    "Error",
                    "La librería 'pdf2image' no está instalada.\n\n"
                    "Para cargar archivos PDF, instala:\n"
                    "pip install pdf2image\n\n"
                    "También necesitas instalar Poppler:\n"
                    "https://github.com/oschwartz10612/poppler-windows/releases"
                )
                return

            # Convertir primera página del PDF a imagen
            self.status_var.set("📄 Convirtiendo PDF...")
            self.root.update()

            imagenes = convert_from_path(ruta, first_page=1, last_page=1, dpi=200)

            if not imagenes:
                messagebox.showerror("Error", "No se pudo convertir el PDF")
                return

            # Usar la primera página
            self.imagen_original = imagenes[0]  # Guardar original
            self.imagen_actual = self.imagen_original.copy()
            self.zoom_level = 1.0

            # Mostrar en canvas
            self.mostrar_imagen()

            self.info_imagen.config(text=f"📄 PDF • {self.imagen_actual.width}x{self.imagen_actual.height} px • Zoom: 100%")

            self.status_var.set("✅ PDF cargado correctamente")

        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar PDF:\n{str(e)}")
            import traceback
            traceback.print_exc()
            self.status_var.set("❌ Error cargando PDF")

    def mostrar_imagen(self):
        """Mostrar imagen en el canvas"""
        if self.imagen_actual is None:
            return

        # Obtener tamaño del canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width, canvas_height = 800, 600

        # Redimensionar imagen para ajustar al canvas
        img = self.imagen_actual.copy()
        img.thumbnail((canvas_width - 20, canvas_height - 20), Image.Resampling.LANCZOS)

        # Convertir a PhotoImage
        self.photo = ImageTk.PhotoImage(img)

        # Mostrar en canvas
        self.canvas.delete("all")
        x = (canvas_width - img.width) // 2
        y = (canvas_height - img.height) // 2
        self.canvas.create_image(x, y, image=self.photo, anchor=tk.NW)

    def mostrar_imagen_con_boxes(self, imagen_cv):
        """
        Mostrar imagen con bounding boxes en el canvas
        Estilo Transkribus - visualización de líneas detectadas

        Args:
            imagen_cv: Imagen de OpenCV (BGR) con boxes dibujados
        """
        # Convertir de BGR (OpenCV) a RGB (PIL)
        imagen_rgb = cv2.cvtColor(imagen_cv, cv2.COLOR_BGR2RGB)

        # Convertir a PIL Image
        img_pil = Image.fromarray(imagen_rgb)

        # Guardar como imagen actual
        self.imagen_actual = img_pil

        # Mostrar en canvas
        self.mostrar_imagen()

        # Actualizar info
        height, width = imagen_cv.shape[:2]
        self.info_imagen.config(text=f"📏 {width}x{height} px (Líneas detectadas)")

    def zoom(self, factor):
        """Hacer zoom en la imagen"""
        if self.imagen_original is None:
            return

        # Actualizar nivel de zoom
        self.zoom_level *= factor

        # Calcular nuevo tamaño basado en la imagen original
        width, height = self.imagen_original.size
        new_width = int(width * self.zoom_level)
        new_height = int(height * self.zoom_level)

        # Redimensionar desde la imagen original (mejor calidad)
        self.imagen_actual = self.imagen_original.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS
        )

        # Actualizar canvas
        self.mostrar_imagen()

        # Actualizar info con nivel de zoom
        zoom_percent = int(self.zoom_level * 100)
        self.info_imagen.config(
            text=f"📏 {self.imagen_original.width}x{self.imagen_original.height} px • Zoom: {zoom_percent}%"
        )

    def reset_zoom(self):
        """Resetear zoom a 100%"""
        if self.imagen_original is None:
            return

        # Restaurar imagen original
        self.imagen_actual = self.imagen_original.copy()
        self.zoom_level = 1.0

        # Actualizar canvas
        self.mostrar_imagen()

        # Actualizar info
        self.info_imagen.config(
            text=f"📏 {self.imagen_original.width}x{self.imagen_original.height} px • Zoom: 100%"
        )

    def segmentar_lineas(self):
        """Segmentar líneas del documento con visualización estilo Transkribus"""
        if not self.documento_actual:
            messagebox.showwarning("Advertencia", "Selecciona un documento primero")
            return

        try:
            # Mostrar progreso
            self.status_var.set("🔪 Segmentando líneas...")
            self.root.update()

            # Obtener ruta de la imagen
            ruta_imagen = self.documento_actual['ruta']

            # Segmentar CON VISUALIZACIÓN (estilo Transkribus)
            lineas_imagenes, imagen_con_boxes, boxes_info = self.segmentador.segmentar_con_visualizacion(ruta_imagen)

            if not lineas_imagenes:
                messagebox.showwarning("Advertencia",
                                     "No se detectaron líneas en el documento.\n"
                                     "Verifica que la imagen tenga texto visible.")
                self.status_var.set("⚠️ No se detectaron líneas")
                return

            # Mostrar imagen con bounding boxes en el canvas
            self.mostrar_imagen_con_boxes(imagen_con_boxes)

            # Guardar líneas en base de datos
            for i, linea_img in enumerate(lineas_imagenes):
                # Guardar imagen de línea en carpeta temporal
                linea_dir = Path("interfaz/temp/lineas") / f"doc_{self.documento_actual['id']}"
                linea_dir.mkdir(parents=True, exist_ok=True)

                linea_path = linea_dir / f"linea_{i+1:03d}.png"
                cv2.imwrite(str(linea_path), linea_img)

                # Agregar a base de datos
                self.db.agregar_linea(
                    documento_id=self.documento_actual['id'],
                    numero_linea=i+1,
                    ruta_imagen=str(linea_path)
                )

            # Actualizar lista de líneas
            self.cargar_lineas_documento()

            # Actualizar estado del documento
            self.db.actualizar_estado_documento(
                self.documento_actual['id'],
                'segmentado'
            )

            messagebox.showinfo("Éxito",
                              f"✅ Se segmentaron {len(lineas_imagenes)} líneas correctamente")
            self.status_var.set(f"✅ {len(lineas_imagenes)} líneas segmentadas")

            # Actualizar estadísticas
            self.actualizar_estadisticas()

        except Exception as e:
            messagebox.showerror("Error", f"Error al segmentar:\n{str(e)}")

    def transcribir_documento(self):
        """Transcribir documento con IA"""
        if not self.documento_actual:
            messagebox.showwarning("Advertencia", "Selecciona un documento primero")
            return

        # Verificar que tenga líneas segmentadas
        lineas = self.db.obtener_lineas_documento(self.documento_actual['id'])
        if not lineas:
            messagebox.showwarning("Advertencia",
                                 "Primero debes segmentar el documento en líneas.\n"
                                 "Usa el botón 'Segmentar Líneas'")
            return

        # Verificar que el modelo esté cargado
        if not self.transcriptor.esta_disponible():
            respuesta = messagebox.askyesno(
                "Modelo no disponible",
                "El modelo de transcripción no está cargado.\n\n"
                "¿Deseas continuar de todas formas?\n"
                "(Se usará el modelo sin entrenar para prueba)"
            )
            if not respuesta:
                return

            # Intentar cargar modelo
            self.status_var.set("📥 Cargando modelo...")
            self.root.update()

            # Buscar modelo en rutas comunes
            rutas_modelo = [
                "models/modelo_final.keras",
                "models/best_model.keras",
                "modelo_final.keras"
            ]

            modelo_encontrado = False
            for ruta in rutas_modelo:
                if os.path.exists(ruta):
                    self.transcriptor.cargar_modelo(ruta)
                    modelo_encontrado = True
                    break

            if not modelo_encontrado:
                messagebox.showinfo("Info",
                                  "No se encontró modelo entrenado.\n"
                                  "Se usará modelo sin entrenar para demostración.")

        try:
            self.status_var.set("🤖 Transcribiendo con IA...")
            self.root.update()

            # Obtener rutas de imágenes de líneas
            rutas_lineas = [linea[2] for linea in lineas]

            # Transcribir en lote
            resultados = self.transcriptor.transcribir_lote(
                rutas_lineas,
                verbose=False
            )

            # Guardar resultados en base de datos
            lineas_transcritas = 0
            for linea, resultado in zip(lineas, resultados):
                linea_id = linea[0]

                # Actualizar transcripción
                self.db.actualizar_transcripcion(
                    linea_id,
                    resultado['texto'],
                    confianza=resultado.get('confianza', 0.0)
                )

                lineas_transcritas += 1

            # Actualizar estado del documento
            self.db.actualizar_estado_documento(
                self.documento_actual['id'],
                'transcrito'
            )

            # Actualizar interfaz
            self.cargar_lineas_documento()
            self.actualizar_estadisticas()

            messagebox.showinfo("Éxito",
                              f"✅ Se transcribieron {lineas_transcritas} líneas correctamente")
            self.status_var.set(f"✅ {lineas_transcritas} líneas transcritas")

        except Exception as e:
            messagebox.showerror("Error", f"Error al transcribir:\n{str(e)}")
            import traceback
            traceback.print_exc()
            self.status_var.set("❌ Error en transcripción")

    def cargar_lineas_documento(self):
        """Cargar líneas del documento actual"""
        if not self.documento_actual:
            return

        self.lista_lineas.delete(0, tk.END)

        lineas = self.db.obtener_lineas_documento(self.documento_actual['id'])
        self.lineas_actuales = lineas

        for linea in lineas:
            linea_id, num, ruta, trans, conf, revisado, fecha = linea
            estado = "✔️" if revisado else "⏳"
            conf_str = f"({conf:.1%})" if conf else ""
            texto = f"{estado} Línea {num} {conf_str}"
            self.lista_lineas.insert(tk.END, texto)

    def seleccionar_linea(self, event):
        """Seleccionar una línea de la lista - Abre ventana de transcripción"""
        selection = self.lista_lineas.curselection()
        if not selection:
            return

        idx = selection[0]
        linea = self.lineas_actuales[idx]

        self.linea_seleccionada = linea

        # Abrir ventana de transcripción grande
        self.abrir_ventana_transcripcion(linea, idx)

    def abrir_ventana_transcripcion(self, linea, idx):
        """Abrir ventana grande para transcribir una línea"""
        linea_id, num, ruta, trans, conf, revisado, fecha = linea

        # Crear ventana popup
        ventana = tk.Toplevel(self.root)
        ventana.title(f"Transcribir Línea {num}")
        ventana.geometry("1000x700")
        ventana.resizable(True, True)

        # Frame principal con padding
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        titulo = ttk.Label(main_frame, text=f"Línea {num}", font=('Arial', 14, 'bold'))
        titulo.pack(pady=(0, 10))

        # Frame para la imagen
        img_frame = ttk.LabelFrame(main_frame, text="Imagen de la línea", padding="10")
        img_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Cargar y mostrar imagen
        try:
            if os.path.exists(ruta):
                img_pil = Image.open(ruta)

                # Escalar imagen para que se vea grande pero quepa en la ventana
                max_width = 950
                max_height = 300
                img_pil.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

                img_tk = ImageTk.PhotoImage(img_pil)

                # Label para mostrar imagen
                img_label = ttk.Label(img_frame, image=img_tk)
                img_label.image = img_tk  # Mantener referencia
                img_label.pack()
            else:
                error_label = ttk.Label(img_frame, text=f"No se encontró la imagen: {ruta}")
                error_label.pack()
        except Exception as e:
            error_label = ttk.Label(img_frame, text=f"Error al cargar imagen: {str(e)}")
            error_label.pack()

        # Frame para transcripción
        trans_frame = ttk.LabelFrame(main_frame, text="Transcripción", padding="10")
        trans_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Text widget grande con scrollbar
        text_scroll = ttk.Scrollbar(trans_frame)
        text_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        text_widget = tk.Text(
            trans_frame,
            height=10,
            width=80,
            font=('Arial', 12),
            wrap=tk.WORD,
            yscrollcommand=text_scroll.set
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_scroll.config(command=text_widget.yview)

        # Insertar transcripción existente
        if trans:
            text_widget.insert("1.0", trans)

        # Frame para botones
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        # Función para guardar
        def guardar_y_cerrar():
            nueva_trans = text_widget.get("1.0", tk.END).strip()
            try:
                self.db.actualizar_transcripcion(linea_id, nueva_trans)
                self.cargar_lineas_documento()
                self.actualizar_estadisticas()
                messagebox.showinfo("Éxito", "Transcripción guardada correctamente", parent=ventana)
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar:\n{str(e)}", parent=ventana)

        # Función para marcar como revisado
        def marcar_y_cerrar():
            nueva_trans = text_widget.get("1.0", tk.END).strip()
            try:
                # Primero guardar transcripción
                self.db.actualizar_transcripcion(linea_id, nueva_trans)
                # Luego marcar como revisado
                self.db.marcar_revisado(linea_id, True)
                self.cargar_lineas_documento()
                self.actualizar_estadisticas()
                messagebox.showinfo("Éxito", "Línea guardada y marcada como revisada", parent=ventana)
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al marcar:\n{str(e)}", parent=ventana)

        # Botones
        btn_guardar = ttk.Button(
            btn_frame,
            text="Guardar",
            command=guardar_y_cerrar
        )
        btn_guardar.pack(side=tk.LEFT, padx=5)

        btn_marcar = ttk.Button(
            btn_frame,
            text="Guardar y Marcar como Revisada",
            command=marcar_y_cerrar
        )
        btn_marcar.pack(side=tk.LEFT, padx=5)

        btn_cancelar = ttk.Button(
            btn_frame,
            text="Cancelar",
            command=ventana.destroy
        )
        btn_cancelar.pack(side=tk.LEFT, padx=5)

        # Focus en el text widget
        text_widget.focus_set()

        # Hacer ventana modal
        ventana.transient(self.root)
        ventana.grab_set()

    def guardar_transcripcion(self):
        """Guardar transcripción editada"""
        if not self.linea_seleccionada:
            messagebox.showwarning("Advertencia", "Selecciona una línea primero")
            return

        transcripcion = self.texto_transcripcion.get("1.0", tk.END).strip()

        try:
            linea_id = self.linea_seleccionada[0]
            self.db.actualizar_transcripcion(linea_id, transcripcion)

            messagebox.showinfo("Éxito", "Transcripción guardada correctamente")
            self.cargar_lineas_documento()

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar:\n{str(e)}")

    def marcar_revisado(self):
        """Marcar línea como revisada"""
        if not self.linea_seleccionada:
            messagebox.showwarning("Advertencia", "Selecciona una línea primero")
            return

        try:
            linea_id = self.linea_seleccionada[0]
            self.db.marcar_revisado(linea_id, True)

            messagebox.showinfo("Éxito", "Línea marcada como revisada")
            self.cargar_lineas_documento()
            self.actualizar_estadisticas()

        except Exception as e:
            messagebox.showerror("Error", f"Error al marcar:\n{str(e)}")

    def exportar_resultados(self):
        """Exportar resultados a archivo de texto"""
        if not self.documento_actual:
            messagebox.showwarning("Advertencia", "Selecciona un documento primero")
            return

        archivo = filedialog.asksaveasfilename(
            title="Guardar transcripción",
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")]
        )

        if not archivo:
            return

        try:
            texto = self.db.exportar_transcripciones(self.documento_actual['id'])

            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(f"Transcripción del documento: {self.documento_actual['nombre']}\n")
                f.write(f"Fecha de exportación: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
                f.write("="*80 + "\n\n")
                f.write(texto)

            messagebox.showinfo("Éxito", f"Transcripción exportada a:\n{archivo}")

        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar:\n{str(e)}")

    def actualizar_estadisticas(self):
        """Actualizar estadísticas en el panel inferior"""
        stats = self.db.obtener_estadisticas()

        self.stat_documentos.config(text=str(stats['total_documentos']))
        self.stat_lineas.config(text=str(stats['total_lineas']))
        self.stat_transcritas.config(text=str(stats['lineas_transcritas']))
        self.stat_revisadas.config(text=str(stats['lineas_revisadas']))

        # Calcular precisión estimada basada en líneas revisadas
        precision_estimada = self.calcular_precision_estimada(stats)
        self.stat_precision.config(text=f"{precision_estimada}%")

    def calcular_precision_estimada(self, stats):
        """
        Calcular precisión estimada del sistema
        - Si hay líneas revisadas: usar porcentaje de revisadas
        - Si hay confianza promedio: usarla
        - Si no: estimar basado en transcritas
        """
        total_lineas = stats['total_lineas']
        lineas_revisadas = stats['lineas_revisadas']
        lineas_transcritas = stats['lineas_transcritas']
        confianza_promedio = stats['confianza_promedio']

        # Si no hay líneas, precisión es 0
        if total_lineas == 0:
            return 0

        # Método 1: Si hay líneas revisadas, usar ese porcentaje como indicador
        if lineas_revisadas > 0 and total_lineas > 0:
            # Las líneas revisadas indican calidad
            precision = int((lineas_revisadas / total_lineas) * 100)
            return min(precision, 100)

        # Método 2: Si hay confianza promedio del modelo
        if confianza_promedio > 0:
            return confianza_promedio

        # Método 3: Si hay líneas transcritas, estimar basado en eso
        if lineas_transcritas > 0:
            # Estimar 75-85% de precisión base para modelo HTR
            base_precision = 80
            # Ajustar según cantidad procesada
            completitud = (lineas_transcritas / total_lineas) * 100
            if completitud > 80:
                return base_precision + 5  # Más datos = mejor estimación
            return base_precision

        # Sin datos suficientes
        return 0

    def salir_aplicacion(self):
        """Salir de la aplicación con confirmación"""
        respuesta = messagebox.askyesno(
            "Salir",
            "¿Estás seguro de que deseas salir?\n\n"
            "Todos los datos están guardados en la base de datos.",
            icon='question'
        )
        if respuesta:
            self.root.quit()
            self.root.destroy()


class VentanaInicio:
    """Ventana de inicio profesional del sistema"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Sistema de Transcripción Paleográfica")
        self.root.geometry("800x600")
        self.root.resizable(False, False)

        # Colores profesionales
        self.color_bg = "#2b1f1a"
        self.color_acento = "#c9a961"
        self.color_texto = "#f5ead6"
        self.color_secundario = "#4a3a30"

        self.root.configure(bg=self.color_bg)

        # Centrar ventana
        self.centrar_ventana()

        # Crear interfaz
        self.crear_interfaz()

        # Variable para controlar si se inicia el sistema
        self.iniciar_sistema = False

    def centrar_ventana(self):
        """Centrar ventana en la pantalla"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def crear_interfaz(self):
        """Crear interfaz de la ventana de inicio"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.color_bg)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)

        # Logo/Icono grande
        tk.Label(main_frame,
                text="📜",
                font=("Segoe UI", 120),
                bg=self.color_bg,
                fg=self.color_acento).pack(pady=(20, 30))

        # Título principal
        tk.Label(main_frame,
                text="SISTEMA DE TRANSCRIPCIÓN\nPALEOGRÁFICA",
                font=("Segoe UI", 28, "bold"),
                bg=self.color_bg,
                fg=self.color_acento,
                justify=tk.CENTER).pack(pady=(0, 10))

        # Subtítulo
        tk.Label(main_frame,
                text="Manuscritos Coloniales • Siglo XVIII",
                font=("Segoe UI", 14),
                bg=self.color_bg,
                fg=self.color_texto,
                justify=tk.CENTER).pack(pady=(0, 5))

        # Tecnologías
        tk.Label(main_frame,
                text="Deep Learning • HTR • CNN • LSTM",
                font=("Segoe UI", 12),
                bg=self.color_bg,
                fg="#8b9a7a",
                justify=tk.CENTER).pack(pady=(0, 40))

        # Descripción
        descripcion = ("Sistema profesional de transcripción automática\n"
                      "de documentos históricos utilizando\n"
                      "Inteligencia Artificial y Deep Learning")
        tk.Label(main_frame,
                text=descripcion,
                font=("Segoe UI", 11),
                bg=self.color_bg,
                fg=self.color_texto,
                justify=tk.CENTER).pack(pady=(0, 50))

        # Frame para botones
        btn_frame = tk.Frame(main_frame, bg=self.color_bg)
        btn_frame.pack(pady=20)

        # Botón INGRESAR
        btn_ingresar = tk.Button(btn_frame,
                                text="🚀  INGRESAR AL SISTEMA",
                                command=self.ingresar_sistema,
                                font=("Segoe UI", 14, "bold"),
                                bg=self.color_acento,
                                fg="white",
                                activebackground="#d4a574",
                                activeforeground="white",
                                relief=tk.FLAT,
                                cursor="hand2",
                                padx=40,
                                pady=15,
                                borderwidth=0)
        btn_ingresar.pack(pady=10)

        # Efecto hover para el botón
        def on_enter(e):
            btn_ingresar.config(bg="#d4a574")

        def on_leave(e):
            btn_ingresar.config(bg=self.color_acento)

        btn_ingresar.bind("<Enter>", on_enter)
        btn_ingresar.bind("<Leave>", on_leave)

        # Botón SALIR
        btn_salir = tk.Button(btn_frame,
                             text="🚪  SALIR",
                             command=self.salir,
                             font=("Segoe UI", 11, "bold"),
                             bg=self.color_secundario,
                             fg=self.color_texto,
                             activebackground="#d8a561",
                             activeforeground="white",
                             relief=tk.FLAT,
                             cursor="hand2",
                             padx=30,
                             pady=10,
                             borderwidth=0)
        btn_salir.pack(pady=5)

        # Footer con versión
        tk.Label(main_frame,
                text="Versión 1.0.0 • 2025",
                font=("Segoe UI", 9),
                bg=self.color_bg,
                fg="#8b8b8b").pack(side=tk.BOTTOM, pady=(40, 0))

    def ingresar_sistema(self):
        """Ingresar al sistema principal"""
        self.iniciar_sistema = True
        self.root.destroy()

    def salir(self):
        """Salir de la aplicación"""
        self.iniciar_sistema = False
        self.root.destroy()

    def ejecutar(self):
        """Ejecutar ventana de inicio"""
        self.root.mainloop()
        return self.iniciar_sistema


def main():
    """Función principal con ventana de inicio"""
    # Mostrar ventana de inicio
    ventana_inicio = VentanaInicio()
    debe_iniciar = ventana_inicio.ejecutar()

    # Si el usuario eligió ingresar, abrir sistema principal
    if debe_iniciar:
        root = tk.Tk()
        app = AplicacionTranscripcion(root)
        root.mainloop()


if __name__ == "__main__":
    main()
