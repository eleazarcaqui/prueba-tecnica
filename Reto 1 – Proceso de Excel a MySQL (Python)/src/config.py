import os
import glob

DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'mysql'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'database': os.getenv('MYSQL_DATABASE', 'reto1_db'),
    'user': os.getenv('MYSQL_USER', 'reto_user'),
    'password': os.getenv('MYSQL_PASSWORD', 'reto_pass')
}

input_files = glob.glob('/app/data/input/*.xlsx')
INPUT_FILE = input_files[0] if input_files else '/app/data/input/datos.xlsx'
OUTPUT_FILE = '/app/output/datos_depurados.xlsx'

SHEET_CLIENTE = 'CLIENTE'
SHEET_TELEFONOS = ['TELEFONO', 'TELEFONOS']  
SHEET_CORREO = ['CORREO', 'CORREOS']  

NOMBRES_MASCULINOS = {
    'JUAN', 'JOSE', 'CARLOS', 'LUIS', 'MIGUEL', 'PEDRO', 'JORGE', 'MANUEL', 
    'FRANCISCO', 'RICARDO', 'FERNANDO', 'ROBERTO', 'DANIEL', 'DIEGO', 'RAUL',
    'ANTONIO', 'CESAR', 'MARIO', 'PABLO', 'JAVIER', 'ANDRES', 'ENRIQUE'
}

NOMBRES_FEMENINOS = {
    'MARIA', 'ANA', 'ROSA', 'CARMEN', 'ELENA', 'PATRICIA', 'LAURA', 'MARTHA',
    'SILVIA', 'CLAUDIA', 'DIANA', 'LUCIA', 'GABRIELA', 'VERONICA', 'ANGELA',
    'SANDRA', 'CAROLINA', 'MONICA', 'PAOLA', 'JULIA', 'TERESA', 'ISABEL'
}