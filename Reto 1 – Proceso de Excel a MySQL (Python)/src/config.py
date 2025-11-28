import os

# Configuración de la base de datos
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'mysql'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', 'root'),
    'database': os.getenv('MYSQL_DATABASE', 'reto_db')
}

# Rutas de archivos
INPUT_FILE = 'data/input/DATA_POSTULANTE_DESARROLLADOR.xlsx'
OUTPUT_FILE = 'data/output/DATA_DEPURADO.xlsx'

# Nombres de las pestañas del Excel
SHEET_NAMES = {
    'cliente': 'CLIENTE',
    'telefono': 'TELEFONOS',
    'correo': 'CORREOS'
}

# Nombres de las tablas en MySQL
TABLE_NAMES = {
    'cliente': 'cliente',
    'telefono': 'telefono',
    'correo': 'correo'
}

