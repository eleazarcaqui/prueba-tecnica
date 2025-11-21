import re
from email_validator import validate_email, EmailNotValidError

def validar_formato_celular_peru(telefono):
    """
    Valida que el teléfono sea un celular válido de Perú.
    Formato: 9 dígitos comenzando con 9
    Ejemplos válidos: 987654321, 912345678
    """
    if not telefono or str(telefono).strip() == '':
        return False
    
    telefono_str = str(telefono).strip()
   
    telefono_limpio = re.sub(r'[^0-9]', '', telefono_str)
    
    if len(telefono_limpio) == 9 and telefono_limpio[0] == '9':
        return True
    
    return False

def validar_email(email):
    """
    Valida que el correo tenga un formato válido.
    """
    if not email or str(email).strip() == '':
        return False
    
    try:
        validate_email(str(email).strip())
        return True
    except EmailNotValidError:
        return False

def normalizar_documento(documento):
    """
    Normaliza el documento a 8 caracteres con ceros a la izquierda.
    """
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
    """
    Limpia y normaliza el número de teléfono.
    """
    if not telefono:
        return None
    
    telefono_str = str(telefono).strip()
    telefono_limpio = re.sub(r'[^0-9]', '', telefono_str)
    
    return telefono_limpio if telefono_limpio else None