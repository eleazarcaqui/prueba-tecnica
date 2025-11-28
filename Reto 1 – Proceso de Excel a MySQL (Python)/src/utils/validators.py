import pandas as pd
import re

def normalize_documento(doc):
    """
    Normaliza el documento a 8 caracteres con ceros a la izquierda
    """
    if pd.isna(doc):
        return None
    
    # Convertir a string y eliminar espacios
    doc_str = str(doc).strip()
    
    # Eliminar puntos decimales si los tiene (ej: 12345678.0)
    if '.' in doc_str:
        doc_str = doc_str.split('.')[0]
    
    # Eliminar caracteres no numéricos
    doc_str = re.sub(r'\D', '', doc_str)
    
    # Si está vacío después de limpieza, retornar None
    if not doc_str:
        return None
    
    # Completar con ceros a la izquierda hasta 8 caracteres
    doc_normalizado = doc_str.zfill(8)
    
    # Si tiene más de 8 caracteres, tomar solo los últimos 8
    if len(doc_normalizado) > 8:
        doc_normalizado = doc_normalizado[-8:]
    
    return doc_normalizado

def validar_celular_peru(telefono):
    """
    Valida que el teléfono sea un celular válido de Perú.
    En Perú, los celulares tienen 9 dígitos y empiezan con 9
    """
    if pd.isna(telefono):
        return False
    
    # Convertir a string y limpiar
    tel_str = str(telefono).strip()
    
    # Eliminar puntos decimales
    if '.' in tel_str:
        tel_str = tel_str.split('.')[0]
    
    # Eliminar caracteres no numéricos
    tel_str = re.sub(r'\D', '', tel_str)
    
    # Validar que tenga 9 dígitos y empiece con 9
    if len(tel_str) == 9 and tel_str[0] == '9':
        return True
    
    return False

def validar_email(email):
    """
    Valida que el correo tenga un formato válido básico
    """
    if pd.isna(email):
        return False
    
    email_str = str(email).strip().lower()
    
    # Si está vacío
    if not email_str:
        return False
    
    # Patrón básico de validación de email
    patron = r'^[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(patron, email_str):
        return True
    
    return False