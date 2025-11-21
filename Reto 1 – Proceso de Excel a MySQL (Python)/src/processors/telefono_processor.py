import pandas as pd
from datetime import datetime
import re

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

def limpiar_telefono(telefono):
    """Limpia y normaliza el número de teléfono."""
    if not telefono:
        return None
    
    telefono_str = str(telefono).strip()
    telefono_limpio = re.sub(r'[^0-9]', '', telefono_str)
    
    return telefono_limpio if telefono_limpio else None

def validar_formato_celular_peru(telefono):
    """
    Valida que el teléfono sea un celular válido de Perú.
    Formato: 9 dígitos comenzando con 9
    """
    if not telefono or str(telefono).strip() == '':
        return False
    
    telefono_str = str(telefono).strip()
    telefono_limpio = re.sub(r'[^0-9]', '', telefono_str)
    
    if len(telefono_limpio) == 9 and telefono_limpio[0] == '9':
        return True
    
    return False

def normalizar_fecha_mes_año(fecha):
    """Normaliza fechas que solo tienen mes y año."""
    if pd.isna(fecha) or fecha == '':
        return None
    
    try:
        fecha_str = str(fecha).strip()
        
        if '-' in fecha_str and len(fecha_str.split('-')) == 3:
            return fecha_str
        
        if '-' in fecha_str and len(fecha_str.split('-')) == 2:
            return f"{fecha_str}-01"
        
        if len(fecha_str) == 6 and fecha_str.isdigit():
            año = fecha_str[:4]
            mes = fecha_str[4:6]
            return f"{año}-{mes}-01"
        
        if isinstance(fecha, (datetime, pd.Timestamp)):
            return fecha.strftime('%Y-%m-01')
        
        try:
            fecha_obj = pd.to_datetime(fecha)
            return fecha_obj.strftime('%Y-%m-01')
        except:
            pass
        
        return None
    
    except (ValueError, TypeError):
        return None

def procesar_telefono(df):
    """Procesa y limpia los datos de la pestaña TELEFONOS."""
    print("\n" + "="*60)
    print("PROCESANDO PESTAÑA: TELEFONOS")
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
    
    # 2. Validar y limpiar TELEFONO
    print("\n2. Validando teléfonos celulares...")
    
    telefono_col = None
    for col in ['TELEFONO', 'TELÉFONO', 'TELEFONOS' 'CELULAR', 'NUMERO', 'NÚMERO']:
        if col in df_limpio.columns:
            telefono_col = col
            break
    
    if not telefono_col:
        print("   ⚠ ADVERTENCIA: No se encontró columna de teléfono")
        return pd.DataFrame()
    
    df_limpio['TELEFONO'] = df_limpio[telefono_col].apply(limpiar_telefono)
    df_limpio['es_celular_valido'] = df_limpio['TELEFONO'].apply(validar_formato_celular_peru)
    
    celulares_validos = df_limpio['es_celular_valido'].sum()
    celulares_invalidos = len(df_limpio) - celulares_validos
    
    print(f"   Celulares válidos: {celulares_validos}")
    print(f"   Celulares inválidos (eliminados): {celulares_invalidos}")
    
    df_limpio = df_limpio[df_limpio['es_celular_valido'] == True]
    df_limpio = df_limpio.drop(columns=['es_celular_valido'])
    
    # 3. Normalizar FECHA_ACTUALIZACION
    print("\n3. Normalizando fecha de actualización...")
    if 'FECHA_ACTUALIZACION' in df_limpio.columns:
        df_limpio['FECHA_ACTUALIZACION'] = df_limpio['FECHA_ACTUALIZACION'].apply(normalizar_fecha_mes_año)
        fechas_validas = df_limpio['FECHA_ACTUALIZACION'].notna().sum()
        print(f"   Fechas procesadas: {fechas_validas}")
    else:
        print("   ⚠ ADVERTENCIA: No se encontró columna FECHA_ACTUALIZACION")
    
    registros_finales = len(df_limpio)
    print(f"\n✓ Procesamiento completado")
    print(f"  Registros iniciales: {registros_iniciales}")
    print(f"  Registros finales: {registros_finales}")
    print(f"  Registros eliminados: {registros_iniciales - registros_finales}")
    
    return df_limpio