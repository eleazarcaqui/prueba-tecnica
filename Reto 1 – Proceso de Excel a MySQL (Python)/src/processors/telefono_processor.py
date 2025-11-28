import pandas as pd
import re
from datetime import datetime
from utils.validators import normalize_documento, validar_celular_peru

def normalizar_fecha_actualizacion(fecha_str):
    """
    Convierte formato YYYY-MM a fecha válida YYYY-MM-DD
    Se asume el día 1 del mes
    """
    if pd.isna(fecha_str):
        return None
    
    fecha = str(fecha_str).strip()
    
    # Si ya tiene el formato completo
    if re.match(r'\d{4}-\d{2}-\d{2}', fecha):
        return fecha
    
    # Si tiene formato YYYY-MM
    if re.match(r'\d{4}-\d{2}', fecha):
        return f"{fecha}-01"
    
    # Si tiene formato YYYYMM (sin guiones)
    if re.match(r'\d{6}', fecha):
        year = fecha[:4]
        month = fecha[4:6]
        return f"{year}-{month}-01"
    
    # Intentar parsear y tomar solo año-mes
    try:
        # Intentar varios formatos
        for formato in ['%Y-%m', '%Y/%m', '%Y%m']:
            try:
                fecha_obj = datetime.strptime(fecha, formato)
                return fecha_obj.strftime('%Y-%m-01')
            except ValueError:
                continue
    except:
        pass
    
    print(f"Advertencia: No se pudo normalizar la fecha de actualización: {fecha_str}")
    return None

def procesar_telefono(df):
    """
    Procesa y limpia la pestaña TELEFONO según las reglas definidas
    """
    print("Procesando pestaña TELEFONO...")
    print(f"Registros iniciales: {len(df)}")
    
    # Crear una copia
    df_limpio = df.copy()
    
    # 1. Normalizar DOCUMENTO (8 caracteres con ceros a la izquierda)
    if 'DOCUMENTO' in df_limpio.columns:
        df_limpio['DOCUMENTO'] = df_limpio['DOCUMENTO'].apply(normalize_documento)
    
    # 2. Filtrar solo CELULARES
    registros_antes = len(df_limpio)
    
    # Verificar si existe columna TIPO
    if 'TIPO' in df_limpio.columns:
        # Filtrar por TIPO = 'CELULAR'
        df_limpio = df_limpio[df_limpio['TIPO'].str.upper().str.strip() == 'CELULAR']
        print(f"  - Registros no celulares eliminados (por TIPO): {registros_antes - len(df_limpio)}")
    
    # 3. Validar formato de teléfono celular peruano
    if 'TELEFONO' in df_limpio.columns:
        registros_antes = len(df_limpio)
        df_limpio['TELEFONO_VALIDO'] = df_limpio['TELEFONO'].apply(validar_celular_peru)
        df_limpio = df_limpio[df_limpio['TELEFONO_VALIDO'] == True]
        df_limpio = df_limpio.drop(columns=['TELEFONO_VALIDO'])
        
        registros_eliminados = registros_antes - len(df_limpio)
        if registros_eliminados > 0:
            print(f"  - Registros con teléfono inválido eliminados: {registros_eliminados}")
    
    # 4. Normalizar FECHA_ACTUALIZACION
    if 'FECHA_ACTUALIZACION' in df_limpio.columns:
        df_limpio['FECHA_ACTUALIZACION'] = df_limpio['FECHA_ACTUALIZACION'].apply(
            normalizar_fecha_actualizacion
        )
        # Eliminar registros con fechas inválidas
        registros_antes = len(df_limpio)
        df_limpio = df_limpio[df_limpio['FECHA_ACTUALIZACION'].notna()]
        registros_eliminados = registros_antes - len(df_limpio)
        if registros_eliminados > 0:
            print(f"  - Registros con fecha de actualización inválida eliminados: {registros_eliminados}")
    
    print(f"Registros finales TELEFONO: {len(df_limpio)}")
    
    return df_limpio