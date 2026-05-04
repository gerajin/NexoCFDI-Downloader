import sqlite3
import os
import sys

def resource_path(relative_path):
    """Recursos bundleados (assets, catalogs): extrae de _MEIPASS en onefile."""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)

def get_db_path():
    """data.db vive junto al .exe, nunca en _MEIPASS (sería borrado al cerrar)."""
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "data.db")

def crear_tabla_rfc():
    """Crea las tablas necesarias en data.db si no existen.

    Tablas creadas:
        rfcs: Contribuyentes registrados con sus rutas de certificado FIEL.
        solicitudes: Solicitudes de descarga enviadas al SAT.
        respuestas: Resultado de verificar cada solicitud (estado, paquetes).
        paquetes: IDs de paquetes descargables asociados a cada respuesta.

    También aplica la migración de la columna codigo_estado_solicitud en
    respuestas si la tabla ya existía sin ella.
    """
    db_path = get_db_path()
    conexion = sqlite3.connect(db_path)
    cursor = conexion.cursor()
    #Crea tabla de rfcs
    cursor.execute("""
    
    CREATE TABLE IF NOT EXISTS rfcs(
                   rfc TEXT PRIMARY KEY UNIQUE NOT NULL,
                   nombre TEXT NOT NULL,
                   regimen INTEGER,
                   ruta_cer TEXT NOT NULL,
                   ruta_key TEXT NOT NULL,
                   ruta_pass TEXT
                   )
                                   
        """)
    #Crea tabla de solicitudes
    cursor.execute("""CREATE TABLE IF NOT EXISTS solicitudes(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   solicitante TEXT,
                   fecha_inicial TEXT,
                   fecha_final TEXT,
                   tipo_solicitud TEXT,
                   estado_comprobante TEXT,
                   id_solicitud TEXT UNIQUE,
                   cod_estatus TEXT,
                   mensaje TEXT,
                   fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                   FOREIGN KEY(solicitante) REFERENCES rfcs(rfc)
                   )
                   """)

    #Crea tabla de respuestas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS respuestas(
                   id_solicitud TEXT PRIMARY KEY,
                   rfc_solicitante TEXT,
                   cod_status INTEGER,
                   codigo_estado_solicitud TEXT,
                   mensaje TEXT,
                   estado INTEGER,
                   numero_cfdis INTEGER,
                   fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                   FOREIGN KEY(id_solicitud) REFERENCES solicitudes(id_solicitud),
                   FOREIGN KEY(rfc_solicitante) REFERENCES rfcs(rfc)
                   )

        """)
   
    #Paquetes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS paquetes(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   id_solicitud TEXT,
                   id_paquete TEXT,
                   cant_descargas INTEGER DEFAULT 0,
                   FOREIGN KEY(id_solicitud) REFERENCES respuestas(id_solicitud)
                   )
        """)
    
    conexion.commit()
    conexion.close()

class Database:
    """Wrapper liviano sobre sqlite3 para ejecutar y consultar queries.

    Mantiene una única conexión abierta durante el ciclo de vida de la app.
    Las claves foráneas están habilitadas por defecto.

    Attributes:
        conn: Conexión sqlite3 activa.
        cursor: Cursor reutilizable para todas las operaciones.
    """

    # Migraciones pendientes: se aplican una vez al abrir la DB
    _MIGRACIONES = [
        "ALTER TABLE respuestas ADD COLUMN codigo_estado_solicitud TEXT",
    ]

    def __init__(self, db_name="data.db"):
        """Abre la conexión a la base de datos, habilita claves foráneas y aplica migraciones.

        Args:
            db_name: Ruta al archivo SQLite. Por defecto 'data.db' en el CWD.
        """
        self.conn = sqlite3.connect(db_name)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.cursor = self.conn.cursor()
        self._aplicar_migraciones()

    def _aplicar_migraciones(self):
        """Aplica ALTER TABLE pendientes de forma idempotente.

        Cada sentencia se ignora si la columna ya existe (OperationalError).
        """
        for sql in self._MIGRACIONES:
            try:
                self.cursor.execute(sql)
                self.conn.commit()
            except sqlite3.OperationalError:
                pass

    def ejecutar(self, query, params=()):
        """Ejecuta una query de escritura (INSERT, UPDATE, DELETE, etc.) y hace commit.

        Args:
            query: SQL a ejecutar con placeholders '?'.
            params: Tupla de valores para los placeholders.

        Returns:
            El cursor después de la ejecución (útil para lastrowid, etc.).
        """
        print(query)
        print(params)
        self.cursor.execute(query, params)
        self.conn.commit()
        return self.cursor

    def consultar(self, query, params=()):
        """Ejecuta una query de lectura y retorna todos los resultados.

        Args:
            query: SQL SELECT con placeholders '?'.
            params: Tupla de valores para los placeholders.

        Returns:
            Lista de tuplas con los resultados. Lista vacía si no hay datos.
        """
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def cerrar(self):
        """Cierra la conexión a la base de datos."""
        self.conn.close()

