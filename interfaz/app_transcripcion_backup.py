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

        # Paleta de colores moderna
        self.color_bg_principal = "#1a1a2e"      # Fondo principal oscuro
        self.color_bg_secundario = "#16213e"     # Fondo paneles
        self.color_bg_card = "#0f3460"           # Fondo tarjetas
        self.color_acento = "#e94560"            # Color acento (rosa/rojo)
        self.color_acento2 = "#00d4ff"           # Acento secundario (cyan)
        self.color_exito = "#06ffa5"             # Verde brillante
        self.color_advertencia = "#ffb800"       # Amarillo/naranja
        self.color_texto = "#f5f5f5"             # Texto claro
        self.color_texto_secundario = "#a0a0a0"  # Texto gris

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
        # Frame principal con fondo oscuro
        main_frame = tk.Frame(self.root, bg=self.color_bg_principal, padx=15, pady=15)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Header con gradiente visual
        header_frame = tk.Frame(main_frame, bg=self.color_bg_principal, height=100)
        header_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))

        # Título con estilo moderno
        title_label = ttk.Label(header_frame,
                               text="📜 Sistema de Transcripción Paleográfica IA",
                               style="Title.TLabel")
        title_label.pack(pady=(5, 0))

        subtitle_label = ttk.Label(header_frame,
                                   text="Manuscritos coloniales siglo XVIII • CNN-LSTM-CTC • Deep Learning",
                                   style="Subtitle.TLabel")
        subtitle_label.pack(pady=(5, 10))

        # Panel izquierdo - Lista de documentos
        self.crear_panel_documentos(main_frame)

        # Panel central - Visualización de imagen
        self.crear_panel_visualizacion(main_frame)

        # Panel derecho - Transcripción y controles
        self.crear_panel_transcripcion(main_frame)

        # Panel inferior - Estadísticas
        self.crear_panel_estadisticas(main_frame)

        # Configurar grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=2)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(2, weight=1)

    def crear_panel_documentos(self, parent):
        """Crear panel izquierdo con lista de documentos - Diseño moderno"""
        panel = tk.Frame(parent, bg=self.color_bg_secundario, relief=tk.FLAT, bd=2)
        panel.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 8))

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
        panel.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=8)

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
                               bg="#2a2a3e",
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
        """Crear panel derecho con transcripción y controles"""
        panel = ttk.LabelFrame(parent, text="✍️ Transcripción", padding="10")
        panel.grid(row=2, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))

        # Información del documento actual
        info_frame = ttk.LabelFrame(panel, text="Información", padding="5")
        info_frame.pack(fill=tk.X, pady=(0, 10))

        self.info_doc = ttk.Label(info_frame, text="Ningún documento seleccionado",
                                  wraplength=250)
        self.info_doc.pack()

        # Botones de procesamiento
        process_frame = ttk.LabelFrame(panel, text="Procesamiento", padding="5")
        process_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(process_frame, text="✂️ Segmentar Líneas",
                  command=self.segmentar_lineas).pack(fill=tk.X, pady=2)
        ttk.Button(process_frame, text="🤖 Transcribir con IA",
                  command=self.transcribir_documento).pack(fill=tk.X, pady=2)

        # Lista de líneas
        lines_frame = ttk.LabelFrame(panel, text="Líneas", padding="5")
        lines_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        scrollbar = ttk.Scrollbar(lines_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.lista_lineas = tk.Listbox(lines_frame,
                                       yscrollcommand=scrollbar.set,
                                       font=("Segoe UI", 9),
                                       height=10)
        self.lista_lineas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.lista_lineas.yview)

        self.lista_lineas.bind('<<ListboxSelect>>', self.seleccionar_linea)

        # Área de transcripción
        trans_frame = ttk.LabelFrame(panel, text="Texto Transcrito", padding="5")
        trans_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.texto_transcripcion = scrolledtext.ScrolledText(trans_frame,
                                                             height=6,
                                                             font=("Consolas", 10),
                                                             wrap=tk.WORD)
        self.texto_transcripcion.pack(fill=tk.BOTH, expand=True)

        # Botones de edición
        edit_frame = ttk.Frame(panel)
        edit_frame.pack(fill=tk.X)

        ttk.Button(edit_frame, text="💾 Guardar",
                  command=self.guardar_transcripcion).pack(side=tk.LEFT, padx=2)
        ttk.Button(edit_frame, text="✔️ Marcar Revisado",
                  command=self.marcar_revisado).pack(side=tk.LEFT, padx=2)
        ttk.Button(edit_frame, text="📄 Exportar",
                  command=self.exportar_resultados).pack(side=tk.LEFT, padx=2)

    def crear_panel_estadisticas(self, parent):
        """Crear panel inferior con estadísticas"""
        panel = ttk.LabelFrame(parent, text="📊 Estadísticas", padding="10")
        panel.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))

        # Frame para las tarjetas de estadísticas
        stats_frame = ttk.Frame(panel)
        stats_frame.pack(fill=tk.X)

        # Tarjetas de estadísticas
        self.stat_documentos = self.crear_tarjeta_stat(stats_frame, "Documentos", "0")
        self.stat_lineas = self.crear_tarjeta_stat(stats_frame, "Líneas", "0")
        self.stat_transcritas = self.crear_tarjeta_stat(stats_frame, "Transcritas", "0")
        self.stat_revisadas = self.crear_tarjeta_stat(stats_frame, "Revisadas", "0")
        self.stat_confianza = self.crear_tarjeta_stat(stats_frame, "Confianza", "0%")

    def crear_tarjeta_stat(self, parent, titulo, valor):
        """Crear una tarjeta de estadística"""
        frame = ttk.Frame(parent, relief=tk.RAISED, borderwidth=1)
        frame.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        ttk.Label(frame, text=titulo, font=("Segoe UI", 9)).pack(pady=(5, 0))
        label_valor = ttk.Label(frame, text=valor,
                               font=("Segoe UI", 16, "bold"),
                               foreground=self.color_secundario)
        label_valor.pack(pady=(0, 5))

        return label_valor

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

    def actualizar_lista_documentos(self):
        """Actualizar lista de documentos"""
        self.lista_documentos.delete(0, tk.END)

        documentos = self.db.obtener_documentos()

        for doc in documentos:
            doc_id, nombre, tipo, fecha, estado, num_lineas, num_transcritas = doc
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

        self.documento_actual = {
            'id': doc[0],
            'nombre': doc[1],
            'ruta': self.db.obtener_documentos()[idx][2],  # Obtener ruta completa
            'tipo': doc[2]
        }

        # Actualizar info
        self.info_doc.config(text=f"Documento: {doc[1]}\n"
                                 f"Tipo: {doc[2]}\n"
                                 f"Líneas: {doc[6]}/{doc[5]}")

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
            self.imagen_actual = Image.fromarray(img)

            # Mostrar en canvas
            self.mostrar_imagen()

            self.info_imagen.config(text=f"Tamaño: {img.shape[1]}x{img.shape[0]} px")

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
            self.imagen_actual = imagenes[0]

            # Mostrar en canvas
            self.mostrar_imagen()

            self.info_imagen.config(text=f"PDF - Página 1\n"
                                        f"Tamaño: {self.imagen_actual.width}x{self.imagen_actual.height} px")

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

    def zoom(self, factor):
        """Hacer zoom en la imagen"""
        if self.imagen_actual is None:
            return

        width, height = self.imagen_actual.size
        new_width = int(width * factor)
        new_height = int(height * factor)

        self.imagen_actual = self.imagen_actual.resize((new_width, new_height),
                                                       Image.Resampling.LANCZOS)
        self.mostrar_imagen()

    def reset_zoom(self):
        """Resetear zoom"""
        if self.documento_actual:
            self.cargar_imagen_documento()

    def segmentar_lineas(self):
        """Segmentar líneas del documento"""
        if not self.documento_actual:
            messagebox.showwarning("Advertencia", "Selecciona un documento primero")
            return

        try:
            # Mostrar progreso
            self.status_var.set("🔪 Segmentando líneas...")
            self.root.update()

            # Obtener ruta de la imagen
            ruta_imagen = self.documento_actual['ruta_original']

            # Segmentar usando el segmentador
            lineas_imagenes = self.segmentador.segmentar_documento(ruta_imagen)

            if not lineas_imagenes:
                messagebox.showwarning("Advertencia",
                                     "No se detectaron líneas en el documento.\n"
                                     "Verifica que la imagen tenga texto visible.")
                self.status_var.set("⚠️ No se detectaron líneas")
                return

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
        """Seleccionar una línea de la lista"""
        selection = self.lista_lineas.curselection()
        if not selection:
            return

        idx = selection[0]
        linea = self.lineas_actuales[idx]

        self.linea_seleccionada = linea

        # Mostrar transcripción
        transcripcion = linea[3] if linea[3] else ""
        self.texto_transcripcion.delete("1.0", tk.END)
        self.texto_transcripcion.insert("1.0", transcripcion)

        # Cargar imagen de la línea si existe
        # TODO: implementar visualización de línea individual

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
        self.stat_confianza.config(text=f"{stats['confianza_promedio']}%")


def main():
    """Función principal"""
    root = tk.Tk()
    app = AplicacionTranscripcion(root)
    root.mainloop()


if __name__ == "__main__":
    main()
