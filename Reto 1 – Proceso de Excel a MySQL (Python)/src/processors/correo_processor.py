import pandas as pd
import re
from email_validator import validate_email, EmailNotValidError

def normalizar_documento(documento):
    """Normaliza el documento a 8 caracteres con ceros a la izquierda."""
    if not documento:
        return None
    
    doc_str = str(documento).strip()
    if '.' in doc_str:
        doc_str = doc_str.split('.')[0]
    
    doc_str = re.sub(r'[^0-9]', '', doc_str)
    
    if not doc_str:
        return None
    
    return doc_str.zfill(8)

def validar_email(email):
    """Valida que el correo tenga un formato válido."""
    if not email or str(email).strip() == '':
        return False
    
    try:
        validate_email(str(email).strip())
        return True
    except EmailNotValidError:
        return False

def procesar_correo(df):
    """Procesa y limpia los datos de la pestaña CORREO."""
    print("\n" + "="*60)
    print("PROCESANDO PESTAÑA: CORREO")
    print("="*60)
    
    df_limpio = df.copy()
    registros_iniciales = len(df_limpio)
    print(f"Registros iniciales: {registros_iniciales}")
    
    print(f"Columnas disponibles: {list(df_limpio.columns)}")
    
    # 1. Normalizar DOCUMENTO
    print("\n1. Normalizando documentos...")
    if 'DOCUMENTO' in df_limpio.columns:
        df_limpio['DOCUMENTO'] = df_limpio['DOCUMENTO'].apply(normalizar_documento)
        df_limpio = df_limpio[df_limpio['DOCUMENTO'].notna()]
        print(f"   Registros con documento válido: {len(df_limpio)}")
    else:
        print("   ⚠ ADVERTENCIA: No se encontró la columna DOCUMENTO")
        return pd.DataFrame()
    
    # 2. Validar CORREO
    print("\n2. Validando correos electrónicos...")
    
    correo_col = None
    for col in ['CORREO', 'EMAIL', 'E-MAIL', 'MAIL']:
        if col in df_limpio.columns:
            correo_col = col
            break
    
    if not correo_col:
        print("   ⚠ ADVERTENCIA: No se encontró columna de correo")
        return pd.DataFrame()
    
    registros_antes = len(df_limpio)
    df_limpio = df_limpio[df_limpio[correo_col].notna()]
    df_limpio = df_limpio[df_limpio[correo_col].astype(str).str.strip() != '']
    
    correos_vacios_eliminados = registros_antes - len(df_limpio)
    print(f"   Correos vacíos eliminados: {correos_vacios_eliminados}")
    
    df_limpio['CORREO'] = df_limpio[correo_col]
    
    registros_antes = len(df_limpio)
    df_limpio['correo_valido'] = df_limpio['CORREO'].apply(validar_email)
    
    correos_validos = df_limpio['correo_valido'].sum()
    correos_invalidos = len(df_limpio) - correos_validos
    
    print(f"   Correos válidos: {correos_validos}")
    print(f"   Correos inválidos (eliminados): {correos_invalidos}")
    
    df_limpio = df_limpio[df_limpio['correo_valido'] == True]
    df_limpio = df_limpio.drop(columns=['correo_valido'])
    
    # 3. Eliminar duplicados
    print("\n3. Eliminando duplicados...")
    registros_antes = len(df_limpio)
    
    df_limpio['CORREO'] = df_limpio['CORREO'].str.strip().str.lower()
    df_limpio = df_limpio.drop_duplicates(subset=['DOCUMENTO', 'CORREO'], keep='first')
    
    duplicados_eliminados = registros_antes - len(df_limpio)
    print(f"   Duplicados eliminados: {duplicados_eliminados}")
    
    registros_finales = len(df_limpio)
    print(f"\n✓ Procesamiento completado")
    print(f"  Registros iniciales: {registros_iniciales}")
    print(f"  Registros finales: {registros_finales}")
    print(f"  Registros eliminados: {registros_iniciales - registros_finales}")
    
    return df_limpio