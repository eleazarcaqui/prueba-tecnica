import pandas as pd
from utils.validators import normalize_documento, validar_email

def procesar_correo(df):
    """
    Procesa y limpia la pestaña CORREO según las reglas definidas
    """
    print("Procesando pestaña CORREO...")
    print(f"Registros iniciales: {len(df)}")
    
    # Crear una copia
    df_limpio = df.copy()
    
    # 1. Normalizar DOCUMENTO (8 caracteres con ceros a la izquierda)
    if 'DOCUMENTO' in df_limpio.columns:
        df_limpio['DOCUMENTO'] = df_limpio['DOCUMENTO'].apply(normalize_documento)
    
    # 2. Eliminar registros con correo vacío
    if 'CORREO' in df_limpio.columns:
        registros_antes = len(df_limpio)
        df_limpio = df_limpio[df_limpio['CORREO'].notna()]
        df_limpio = df_limpio[df_limpio['CORREO'].astype(str).str.strip() != '']
        
        registros_eliminados = registros_antes - len(df_limpio)
        if registros_eliminados > 0:
            print(f"  - Registros con correo vacío eliminados: {registros_eliminados}")
        
        # 3. Validar formato de correo electrónico
        registros_antes = len(df_limpio)
        df_limpio['CORREO_VALIDO'] = df_limpio['CORREO'].apply(validar_email)
        df_limpio = df_limpio[df_limpio['CORREO_VALIDO'] == True]
        df_limpio = df_limpio.drop(columns=['CORREO_VALIDO'])
        
        registros_eliminados = registros_antes - len(df_limpio)
        if registros_eliminados > 0:
            print(f"  - Registros con correo inválido eliminados: {registros_eliminados}")
    
    # 4. Eliminar duplicados por combinación DOCUMENTO + CORREO
    registros_antes = len(df_limpio)
    df_limpio = df_limpio.drop_duplicates(subset=['DOCUMENTO', 'CORREO'], keep='first')
    
    registros_eliminados = registros_antes - len(df_limpio)
    if registros_eliminados > 0:
        print(f"  - Registros duplicados eliminados: {registros_eliminados}")
    
    print(f"Registros finales CORREO: {len(df_limpio)}")
    
    return df_limpio