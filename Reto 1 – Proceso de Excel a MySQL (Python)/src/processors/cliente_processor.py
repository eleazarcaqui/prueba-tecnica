import pandas as pd
from datetime import datetime
import re
from utils.validators import normalize_documento

# Lista de nombres masculinos y femeninos comunes en Perú
NOMBRES_MASCULINOS = {
    'JUAN', 'CARLOS', 'JOSE', 'LUIS', 'MIGUEL', 'MARIO', 'PEDRO', 'DANIEL', 
    'JORGE', 'OSCAR', 'CESAR', 'ARTURO', 'EDWIN', 'FELIX', 'MARCO', 'VICTOR',
    'HERNAN', 'RICARDO', 'ROBERTO', 'FERNANDO', 'MANUEL', 'ENRIQUE', 'RAUL',
    'JESUS', 'HENRY', 'FRANK', 'WILLER', 'FREDDY', 'SIGIFREDO', 'SEGUNDO',
    'ARNALDO', 'CATALINO', 'MARCOS', 'FRANCISCO', 'FELIX', 'BERNABE', 'ARTURO',
    'ARCADIO', 'MARIO', 'NAZARIO', 'BENJAMIN', 'WILMER', 'NAZARIO', 'JACINTO',
    'PEDRO', 'CESAR', 'JORGE', 'FREDDY', 'HERNAN', 'ELISVAN', 'VICTOR', 'ISMAEL',
    'JOEL', 'GIORGGIO', 'OTTO'
}

NOMBRES_FEMENINOS = {
    'MARIA', 'ROSA', 'CARMEN', 'ANA', 'JULIA', 'KARINA', 'RITA', 'DORA', 
    'PATROCINIA', 'ROSALINA', 'ASTRIA', 'NELLY', 'LIDIA', 'ISABEL', 'GLADYS',
    'URSULA', 'CLEOFI', 'ZOILA', 'SEGUNDA', 'FELIPA', 'TELESTERIA', 'CARMEN',
    'FIDELA', 'PETRONILA', 'ANGEL', 'VIRGINIA', 'JUANA', 'ADELAIDA', 'GRACIELA'
}

def inferir_genero(nombres_str):
    """
    Intenta inferir el género a partir del primer nombre.
    Retorna 'Masculino', 'Femenino' o None
    """
    if pd.isna(nombres_str) or nombres_str == '':
        return None
    
    # Extraer el primer nombre
    nombres = str(nombres_str).strip().upper().split()
    if not nombres:
        return None
    
    primer_nombre = nombres[0]
    
    # Buscar en las listas
    if primer_nombre in NOMBRES_MASCULINOS:
        return 'Masculino'
    elif primer_nombre in NOMBRES_FEMENINOS:
        return 'Femenino'
    
    return None

def normalizar_fecha(fecha):
    """
    Convierte diferentes formatos de fecha a YYYY-MM-DD
    """
    if pd.isna(fecha):
        return None
    
    # Si ya es datetime
    if isinstance(fecha, datetime):
        return fecha.strftime('%Y-%m-%d')
    
    fecha_str = str(fecha).strip()
    
    # Intentar diferentes formatos
    formatos = [
        '%d/%m/%Y',
        '%Y-%m-%d',
        '%d-%m-%Y',
        '%Y/%m/%d',
        '%d.%m.%Y'
    ]
    
    for formato in formatos:
        try:
            fecha_obj = datetime.strptime(fecha_str, formato)
            return fecha_obj.strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    # Si no se pudo convertir
    print(f"Advertencia: Fecha inválida encontrada: {fecha_str}")
    return None

def procesar_genero(genero_valor, nombres=None):
    """
    Procesa el campo género:
    - 1 o '1' -> 'Masculino'
    - 0 o '0' -> 'Femenino'
    - Si está vacío, intenta inferir del nombre
    """
    # Convertir a string y limpiar
    genero_str = str(genero_valor).strip().upper() if not pd.isna(genero_valor) else ''
    
    # Mapeo directo
    if genero_str == '1' or genero_str == '1.0':
        return 'Masculino'
    elif genero_str == '0' or genero_str == '0.0':
        return 'Femenino'
    elif genero_str in ['MASCULINO', 'M', 'MALE']:
        return 'Masculino'
    elif genero_str in ['FEMENINO', 'F', 'FEMALE']:
        return 'Femenino'
    
    # Si está vacío o es otro valor, intentar inferir
    if nombres:
        genero_inferido = inferir_genero(nombres)
        if genero_inferido:
            return genero_inferido
    
    return 'No Definido'

def procesar_cliente(df):
    """
    Procesa y limpia la pestaña CLIENTE según las reglas definidas
    """
    print("Procesando pestaña CLIENTE...")
    print(f"Registros iniciales: {len(df)}")
    
    # Crear una copia para no modificar el original
    df_limpio = df.copy()
    
    # 1. Normalizar DOCUMENTO (8 caracteres con ceros a la izquierda)
    if 'DOCUMENTO' in df_limpio.columns:
        df_limpio['DOCUMENTO'] = df_limpio['DOCUMENTO'].apply(normalize_documento)
    
    # 2. Normalizar FECHA_NACIMIENTO a formato YYYY-MM-DD
    if 'NACIMIENTO' in df_limpio.columns:
        df_limpio['FECHA_NACIMIENTO'] = df_limpio['NACIMIENTO'].apply(normalizar_fecha)
        # Eliminar registros con fechas inválidas
        registros_antes = len(df_limpio)
        df_limpio = df_limpio[df_limpio['FECHA_NACIMIENTO'].notna()]
        registros_eliminados = registros_antes - len(df_limpio)
        if registros_eliminados > 0:
            print(f"  - Registros con fechas inválidas eliminados: {registros_eliminados}")
    
    # 3. Procesar GENERO
    if 'GENERO' in df_limpio.columns:
        # Si existe columna de NOMBRES, usarla para inferencia
        nombres_col = None
        if 'NOMBRES' in df_limpio.columns:
            nombres_col = 'NOMBRES'
        
        df_limpio['GENERO'] = df_limpio.apply(
            lambda row: procesar_genero(
                row['GENERO'], 
                row[nombres_col] if nombres_col else None
            ), 
            axis=1
        )
        
        # Contar géneros no definidos
        no_definidos = len(df_limpio[df_limpio['GENERO'] == 'No Definido'])
        if no_definidos > 0:
            print(f"  - Registros con género 'No Definido': {no_definidos}")
    
    print(f"Registros finales CLIENTE: {len(df_limpio)}")
    
    return df_limpio