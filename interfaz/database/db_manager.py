"""
Base de datos SQLite para historial de transcripciones
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path

class DatabaseManager:
    """Gestor de base de datos para el sistema de transcripción"""

    def __init__(self, db_path="interfaz/database/transcripciones.db"):
        self.db_path = db_path
        self.ensure_db_exists()

    def ensure_db_exists(self):
        """Crear base de datos y tablas si no existen"""
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Tabla de documentos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_archivo TEXT NOT NULL,
                ruta_original TEXT NOT NULL,
                tipo_archivo TEXT NOT NULL,
                fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                estado TEXT DEFAULT 'pendiente'
            )
        """)

        # Tabla de líneas segmentadas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS lineas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                documento_id INTEGER NOT NULL,
                numero_linea INTEGER NOT NULL,
                ruta_imagen TEXT NOT NULL,
                transcripcion TEXT,
                confianza REAL,
                fecha_transcripcion TIMESTAMP,
                revisado BOOLEAN DEFAULT 0,
                FOREIGN KEY (documento_id) REFERENCES documentos(id)
            )
        """)

        # Tabla de historial de cambios
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historial (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                linea_id INTEGER NOT NULL,
                transcripcion_anterior TEXT,
                transcripcion_nueva TEXT,
                fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tipo_cambio TEXT,
                FOREIGN KEY (linea_id) REFERENCES lineas(id)
            )
        """)

        # Tabla de configuración
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuracion (
                clave TEXT PRIMARY KEY,
                valor TEXT NOT NULL,
                descripcion TEXT,
                fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def agregar_documento(self, nombre_archivo, ruta_original, tipo_archivo):
        """Agregar un nuevo documento a la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO documentos (nombre_archivo, ruta_original, tipo_archivo)
            VALUES (?, ?, ?)
        """, (nombre_archivo, ruta_original, tipo_archivo))

        doc_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return doc_id

    def agregar_linea(self, documento_id, numero_linea, ruta_imagen, transcripcion=None, confianza=None):
        """Agregar una línea segmentada"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO lineas (documento_id, numero_linea, ruta_imagen, transcripcion, confianza, fecha_transcripcion)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (documento_id, numero_linea, ruta_imagen, transcripcion, confianza,
              datetime.now() if transcripcion else None))

        linea_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return linea_id

    def actualizar_transcripcion(self, linea_id, nueva_transcripcion, confianza=None):
        """Actualizar transcripción de una línea"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Obtener transcripción anterior
        cursor.execute("SELECT transcripcion FROM lineas WHERE id = ?", (linea_id,))
        resultado = cursor.fetchone()
        transcripcion_anterior = resultado[0] if resultado else None

        # Actualizar línea
        cursor.execute("""
            UPDATE lineas
            SET transcripcion = ?, confianza = ?, fecha_transcripcion = ?
            WHERE id = ?
        """, (nueva_transcripcion, confianza, datetime.now(), linea_id))

        # Registrar en historial
        cursor.execute("""
            INSERT INTO historial (linea_id, transcripcion_anterior, transcripcion_nueva, tipo_cambio)
            VALUES (?, ?, ?, ?)
        """, (linea_id, transcripcion_anterior, nueva_transcripcion, 'automatica' if confianza else 'manual'))

        conn.commit()
        conn.close()

    def marcar_revisado(self, linea_id, revisado=True):
        """Marcar una línea como revisada"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE lineas SET revisado = ? WHERE id = ?
        """, (1 if revisado else 0, linea_id))

        conn.commit()
        conn.close()

    def obtener_documentos(self, limite=50):
        """Obtener lista de documentos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, nombre_archivo, ruta_original, tipo_archivo, fecha_carga, estado,
                   (SELECT COUNT(*) FROM lineas WHERE documento_id = documentos.id) as num_lineas,
                   (SELECT COUNT(*) FROM lineas WHERE documento_id = documentos.id AND transcripcion IS NOT NULL) as num_transcritas
            FROM documentos
            ORDER BY fecha_carga DESC
            LIMIT ?
        """, (limite,))

        documentos = cursor.fetchall()
        conn.close()

        return documentos

    def obtener_lineas_documento(self, documento_id):
        """Obtener todas las líneas de un documento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, numero_linea, ruta_imagen, transcripcion, confianza, revisado, fecha_transcripcion
            FROM lineas
            WHERE documento_id = ?
            ORDER BY numero_linea
        """, (documento_id,))

        lineas = cursor.fetchall()
        conn.close()

        return lineas

    def obtener_estadisticas(self):
        """Obtener estadísticas generales"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        stats = {}

        # Total documentos
        cursor.execute("SELECT COUNT(*) FROM documentos")
        stats['total_documentos'] = cursor.fetchone()[0]

        # Total líneas
        cursor.execute("SELECT COUNT(*) FROM lineas")
        stats['total_lineas'] = cursor.fetchone()[0]

        # Líneas transcritas
        cursor.execute("SELECT COUNT(*) FROM lineas WHERE transcripcion IS NOT NULL")
        stats['lineas_transcritas'] = cursor.fetchone()[0]

        # Líneas revisadas
        cursor.execute("SELECT COUNT(*) FROM lineas WHERE revisado = 1")
        stats['lineas_revisadas'] = cursor.fetchone()[0]

        # Confianza promedio
        cursor.execute("SELECT AVG(confianza) FROM lineas WHERE confianza IS NOT NULL")
        resultado = cursor.fetchone()[0]
        stats['confianza_promedio'] = round(resultado, 2) if resultado else 0

        conn.close()
        return stats

    def actualizar_estado_documento(self, documento_id, estado):
        """Actualizar estado de un documento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE documentos SET estado = ? WHERE id = ?
        """, (estado, documento_id))

        conn.commit()
        conn.close()

    def eliminar_documento(self, documento_id):
        """Eliminar un documento y todas sus lineas asociadas"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Primero eliminar historial de las lineas del documento
        cursor.execute("""
            DELETE FROM historial
            WHERE linea_id IN (SELECT id FROM lineas WHERE documento_id = ?)
        """, (documento_id,))

        # Eliminar lineas del documento
        cursor.execute("""
            DELETE FROM lineas WHERE documento_id = ?
        """, (documento_id,))

        # Eliminar el documento
        cursor.execute("""
            DELETE FROM documentos WHERE id = ?
        """, (documento_id,))

        conn.commit()
        conn.close()

    def eliminar_lineas_documento(self, documento_id):
        """Eliminar todas las lineas de un documento (para re-segmentar)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Eliminar historial de las lineas
        cursor.execute("""
            DELETE FROM historial
            WHERE linea_id IN (SELECT id FROM lineas WHERE documento_id = ?)
        """, (documento_id,))

        # Eliminar lineas
        cursor.execute("""
            DELETE FROM lineas WHERE documento_id = ?
        """, (documento_id,))

        conn.commit()
        conn.close()

    def exportar_transcripciones(self, documento_id):
        """Exportar todas las transcripciones de un documento"""
        lineas = self.obtener_lineas_documento(documento_id)

        texto_completo = []
        for linea in lineas:
            if linea[3]:  # Si tiene transcripción
                texto_completo.append(linea[3])

        return "\n".join(texto_completo)

    def limpiar_base_datos(self):
        """Limpiar registros antiguos (opcional)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Eliminar documentos sin líneas asociadas
        cursor.execute("""
            DELETE FROM documentos
            WHERE id NOT IN (SELECT DISTINCT documento_id FROM lineas)
            AND fecha_carga < datetime('now', '-30 days')
        """)

        conn.commit()
        conn.close()


if __name__ == "__main__":
    # Prueba del gestor de base de datos
    db = DatabaseManager()
    print("✅ Base de datos inicializada correctamente")

    # Mostrar estadísticas
    stats = db.obtener_estadisticas()
    print(f"\n📊 Estadísticas:")
    print(f"   - Documentos: {stats['total_documentos']}")
    print(f"   - Líneas: {stats['total_lineas']}")
    print(f"   - Transcritas: {stats['lineas_transcritas']}")
    print(f"   - Revisadas: {stats['lineas_revisadas']}")
