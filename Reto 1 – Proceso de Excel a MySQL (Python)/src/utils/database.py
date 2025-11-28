import pymysql
from sqlalchemy import create_engine, text
import pandas as pd
import os

class DatabaseManager:
    def __init__(self):
        self.host = os.getenv('MYSQL_HOST', 'mysql')
        self.port = int(os.getenv('MYSQL_PORT', 3306))
        self.user = os.getenv('MYSQL_USER', 'root')
        self.password = os.getenv('MYSQL_PASSWORD', 'root')
        self.database = os.getenv('MYSQL_DATABASE', 'reto_db')
        
    def create_connection(self):
        """Crea una conexión a MySQL usando SQLAlchemy"""
        connection_string = (
            f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
        )
        return create_engine(connection_string)
    
    def create_database_and_tables(self):
        """Crea la base de datos y las tablas necesarias"""
        print("Creando base de datos y tablas...")
        
        # Conectar sin especificar base de datos
        connection_string = (
            f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}"
        )
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {self.database}"))
            conn.commit()
            print(f"Base de datos '{self.database}' verificada/creada")
        
        # Conexión a la base de datos ya creada
        engine = self.create_connection()
        
        with engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS cliente (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    DOCUMENTO VARCHAR(8) NOT NULL,
                    PATERNO VARCHAR(100),
                    MATERNO VARCHAR(100),
                    NOMBRES VARCHAR(200),
                    NACIMIENTO DATE,
                    DIRECCION TEXT,
                    GENERO VARCHAR(20),
                    ESTADO_CIVIL VARCHAR(50),
                    PADRE VARCHAR(100),
                    MADRE VARCHAR(100),
                    DEUDA DECIMAL(10,2),
                    PRODUCTO VARCHAR(100),
                    UNIQUE KEY unique_documento (DOCUMENTO)
                )
            """))
            
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS telefono (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    DOCUMENTO VARCHAR(8) NOT NULL,
                    TELEFONO VARCHAR(20) NOT NULL,
                    TIPO VARCHAR(20),
                    ORIGEN VARCHAR(50),
                    FECHA_ACTUALIZACION DATE,
                    INDEX idx_documento (DOCUMENTO)
                )
            """))
            
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS correo (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    DOCUMENTO VARCHAR(8) NOT NULL,
                    CORREO VARCHAR(200) NOT NULL,
                    UNIQUE KEY unique_doc_correo (DOCUMENTO, CORREO),
                    INDEX idx_documento (DOCUMENTO)
                )
            """))
            
            conn.commit()
            print("Tablas creadas exitosamente")
    
    def cargar_datos(self, df_cliente, df_telefono, df_correo):
        """Carga los DataFrames procesados a MySQL"""
        print("\nCargando datos a MySQL...")
        engine = self.create_connection()
        
        try:
            # Limpiar tablas
            with engine.connect() as conn:
                conn.execute(text("TRUNCATE TABLE cliente"))
                conn.execute(text("TRUNCATE TABLE telefono"))
                conn.execute(text("TRUNCATE TABLE correo"))
                conn.commit()
            
            # ============================
            #   CARGA DE CLIENTE
            # ============================

            print(f"Cargando {len(df_cliente)} registros en tabla 'cliente'...")

            # Renombrar columna si existe
            if "FECHA_NACIMIENTO" in df_cliente.columns:
                df_cliente = df_cliente.rename(columns={"FECHA_NACIMIENTO": "NACIMIENTO"})

            # Eliminar duplicados de columnas
            df_cliente = df_cliente.loc[:, ~df_cliente.columns.duplicated()]

            # Insertar
            df_cliente.to_sql('cliente', engine, if_exists='append', index=False)
            print("  ✓ Tabla 'cliente' cargada")
            
            # ============================
            #   CARGA DE TELEFONO
            # ============================

            print(f"Cargando {len(df_telefono)} registros en tabla 'telefono'...")
            df_telefono = df_telefono.loc[:, ~df_telefono.columns.duplicated()]
            df_telefono.to_sql('telefono', engine, if_exists='append', index=False)
            print("  ✓ Tabla 'telefono' cargada")
            
            # ============================
            #   CARGA DE CORREO
            # ============================

            print(f"Cargando {len(df_correo)} registros originales en tabla 'correo'...")

            # Quitar columnas duplicadas
            df_correo = df_correo.loc[:, ~df_correo.columns.duplicated()]

            # Normalizar correos
            df_correo['CORREO'] = (
                df_correo['CORREO']
                .astype(str)
                .str.strip()
                .str.lower()
            )

            # Normalizar DOCUMENTO (por si vienen con espacios)
            df_correo['DOCUMENTO'] = df_correo['DOCUMENTO'].astype(str).str.strip()

            # Eliminar duplicados por DOCUMENTO + CORREO
            df_correo = df_correo.drop_duplicates(subset=['DOCUMENTO', 'CORREO'])

            print(f"✔ Registros después de limpieza: {len(df_correo)}")

            # Cargar a MySQL
            df_correo.to_sql('correo', engine, if_exists='append', index=False)

            print("  ✓ Tabla 'correo' cargada")
            print("\n✓ Todos los datos cargados exitosamente a MySQL")

            
        except Exception as e:
            print(f"Error al cargar datos: {str(e)}")
            raise
    
    def verificar_carga(self):
        """Verifica que los datos se hayan cargado correctamente"""
        print("\nVerificando carga de datos...")
        engine = self.create_connection()
        
        with engine.connect() as conn:
            count_cliente = conn.execute(text("SELECT COUNT(*) FROM cliente")).fetchone()[0]
            count_telefono = conn.execute(text("SELECT COUNT(*) FROM telefono")).fetchone()[0]
            count_correo = conn.execute(text("SELECT COUNT(*) FROM correo")).fetchone()[0]
            
            print(f"  - Registros en 'cliente': {count_cliente}")
            print(f"  - Registros en 'telefono': {count_telefono}")
            print(f"  - Registros en 'correo': {count_correo}")
