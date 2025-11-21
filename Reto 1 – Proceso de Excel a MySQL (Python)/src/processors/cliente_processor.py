import pandas as pd
from datetime import datetime
from dateutil import parser
import re

# Nombres comunes para inferencia de género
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

def normalizar_documento(documento):
    """
    Normaliza el documento a 8 caracteres con ceros a la izquierda.
    """
    if not documento:
        return None
    
    doc_str = str(documento).strip()
    
    # Remover decimales si viene como float
    if '.' in doc_str:
        doc_str = doc_str.split('.')[0]
    
    # Limpiar caracteres no numéricos
    doc_str = re.sub(r'[^0-9]', '', doc_str)
    
    if not doc_str:
        return None
    
    # Completar con ceros a la izquierda hasta 8 caracteres
    return doc_str.zfill(8)

def normalizar_fecha(fecha):
    """
    Normaliza fechas a formato YYYY-MM-DD.
    """
    if pd.isna(fecha) or fecha == '':
        return None
    
    try:
        # Si ya es un objeto datetime
        if isinstance(fecha, datetime):
            return fecha.strftime('%Y-%m-%d')
        
        # Si es un timestamp de pandas
        if isinstance(fecha, pd.Timestamp):
            return fecha.strftime('%Y-%m-%d')
        
        # Intentar parsear diferentes formatos
        fecha_parseada = parser.parse(str(fecha), dayfirst=True)
        
        # Validar que la fecha sea razonable (no en el futuro, no muy antigua)
        año_actual = datetime.now().year
        if fecha_parseada.year > año_actual or fecha_parseada.year < 1900:
            return None
        
        return fecha_parseada.strftime('%Y-%m-%d')
    
    except (ValueError, TypeError, parser.ParserError):
        return None

def normalizar_genero(row):
    """
    Normaliza el campo GENERO.
    - 1 → Masculino
    - 0 → Femenino
    - Intenta inferir por nombre si está vacío
    """
    genero = row.get('GENERO', None)
    
    # Si el género está definido como 1 o 0
    if pd.notna(genero):
        genero_str = str(genero).strip().upper()
        
        if genero_str in ['1', '1.0', 'M', 'MASCULINO', 'HOMBRE']:
            return 'Masculino'
        elif genero_str in ['0', '0.0', 'F', 'FEMENINO', 'MUJER']:
            return 'Femenino'
    
    # Intentar inferir por nombre (opcional)
    if 'NOMBRE' in row or 'NOMBRES' in row:
        nombre = row.get('NOMBRE') or row.get('NOMBRES')
        
        if pd.notna(nombre):
            primer_nombre = str(nombre).strip().upper().split()[0]
            
            if primer_nombre in NOMBRES_MASCULINOS:
                return 'Masculino'
            elif primer_nombre in NOMBRES_FEMENINOS:
                return 'Femenino'
    
    # Si no se pudo determinar
    return None

def procesar_cliente(df):
    """
    Procesa y limpia los datos de la pestaña CLIENTE.
    """
    print("\n" + "="*60)
    print("PROCESANDO PESTAÑA: CLIENTE")
    print("="*60)
    
    df_limpio = df.copy()
    registros_iniciales = len(df_limpio)
    print(f"Registros iniciales: {registros_iniciales}")
    
    # Mostrar columnas disponibles
    print(f"Columnas disponibles: {list(df_limpio.columns)}")
    
    # 1. Normalizar DOCUMENTO
    print("\n1. Normalizando documentos...")
    if 'DOCUMENTO' in df_limpio.columns:
        df_limpio['DOCUMENTO'] = df_limpio['DOCUMENTO'].apply(normalizar_documento)
        df_limpio = df_limpio[df_limpio['DOCUMENTO'].notna()]
        print(f"   Registros con documento válido: {len(df_limpio)}")
    else:
        print("   ⚠ ADVERTENCIA: No se encontró la columna DOCUMENTO")
    
    # 2. Normalizar FECHA_NACIMIENTO (buscar columna NACIMIENTO o FECHA_NACIMIENTO)
    print("\n2. Normalizando fechas de nacimiento...")
    fecha_col = None
    if 'NACIMIENTO' in df_limpio.columns:
        fecha_col = 'NACIMIENTO'
    elif 'FECHA_NACIMIENTO' in df_limpio.columns:
        fecha_col = 'FECHA_NACIMIENTO'
    
    if fecha_col:
        df_limpio['FECHA_NACIMIENTO'] = df_limpio[fecha_col].apply(normalizar_fecha)
        fechas_validas = df_limpio['FECHA_NACIMIENTO'].notna().sum()
        fechas_invalidas = len(df_limpio) - fechas_validas
        print(f"   Fechas válidas: {fechas_validas}")
        print(f"   Fechas inválidas: {fechas_invalidas}")
    else:
        print("   ⚠ ADVERTENCIA: No se encontró columna de fecha de nacimiento")
        df_limpio['FECHA_NACIMIENTO'] = None
    
    # 3. Normalizar GENERO (opcional)
    print("\n3. Normalizando género...")
    if 'GENERO' in df_limpio.columns:
        df_limpio['GENERO'] = df_limpio.apply(normalizar_genero, axis=1)
        generos_definidos = df_limpio['GENERO'].notna().sum()
        generos_no_definidos = len(df_limpio) - generos_definidos
        print(f"   Géneros definidos: {generos_definidos}")
        print(f"   Géneros no definidos: {generos_no_definidos}")
    else:
        print("   ⚠ ADVERTENCIA: No se encontró la columna GENERO")
        df_limpio['GENERO'] = None
    
    # Resumen
    registros_finales = len(df_limpio)
    print(f"\n✓ Procesamiento completado")
    print(f"  Registros iniciales: {registros_iniciales}")
    print(f"  Registros finales: {registros_finales}")
    print(f"  Registros eliminados: {registros_iniciales - registros_finales}")
    
    return df_limpio