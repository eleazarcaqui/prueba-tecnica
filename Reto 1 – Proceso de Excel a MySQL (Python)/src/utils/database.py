import mysql.connector
from mysql.connector import Error
import pandas as pd
import time

def conectar_mysql(config, max_intentos=10):
    """
    Conecta a MySQL con reintentos.
    """
    for intento in range(max_intentos):
        try:
            conexion = mysql.connector.connect(**config)
            if conexion.is_connected():
                print(f"✓ Conectado a MySQL exitosamente")
                return conexion
        except Error as e:
            print(f"Intento {intento + 1}/{max_intentos} - Error: {e}")
            if intento < max_intentos - 1:
                time.sleep(5)
    
    raise Exception("No se pudo conectar a MySQL después de varios intentos")

def crear_tablas(conexion):
    """
    Crea las tablas necesarias en la base de datos.
    """
    cursor = conexion.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cliente (
            id INT AUTO_INCREMENT PRIMARY KEY,
            documento VARCHAR(8) UNIQUE NOT NULL,
            fecha_nacimiento DATE,
            genero VARCHAR(20),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS telefono (
            id INT AUTO_INCREMENT PRIMARY KEY,
            documento VARCHAR(8) NOT NULL,
            telefono VARCHAR(20) NOT NULL,
            fecha_actualizacion DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (documento) REFERENCES cliente(documento) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS correo (
            id INT AUTO_INCREMENT PRIMARY KEY,
            documento VARCHAR(8) NOT NULL,
            correo VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY unique_documento_correo (documento, correo),
            FOREIGN KEY (documento) REFERENCES cliente(documento) ON DELETE CASCADE
        )
    """)
    
    conexion.commit()
    print("✓ Tablas creadas exitosamente")

def cargar_dataframe_a_mysql(df, tabla, conexion, columnas_excluir=None):
    """
    Carga un DataFrame a una tabla de MySQL.
    """
    cursor = conexion.cursor()
    
    if columnas_excluir:
        df = df.drop(columns=columnas_excluir, errors='ignore')

    columnas = ', '.join(df.columns)
    placeholders = ', '.join(['%s'] * len(df.columns))
    
    sql = f"INSERT IGNORE INTO {tabla} ({columnas}) VALUES ({placeholders})"
    
    datos = [tuple(x) for x in df.to_numpy()]
    
    try:
        cursor.executemany(sql, datos)
        conexion.commit()
        print(f"✓ {cursor.rowcount} registros insertados en la tabla '{tabla}'")
    except Error as e:
        print(f"✗ Error al cargar datos en '{tabla}': {e}")
        conexion.rollback()
    finally:
        cursor.close()

def limpiar_tablas(conexion):
    """
    Limpia todas las tablas antes de cargar nuevos datos.
    """
    cursor = conexion.cursor()
    
    try:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE correo")
        cursor.execute("TRUNCATE TABLE telefono")
        cursor.execute("TRUNCATE TABLE cliente")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conexion.commit()
        print("✓ Tablas limpiadas exitosamente")
    except Error as e:
        print(f"✗ Error al limpiar tablas: {e}")
    finally:
        cursor.close()