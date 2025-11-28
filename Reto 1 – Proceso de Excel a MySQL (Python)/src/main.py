import pandas as pd
import os
import time
from processors.cliente_processor import procesar_cliente
from processors.telefono_processor import procesar_telefono
from processors.correo_processor import procesar_correo
from utils.database import DatabaseManager

def main():
    print("=" * 70)
    print("RETO 1 - Procesamiento de Excel y Carga a MySQL")
    print("=" * 70)
    
    # Rutas de archivos
    input_file = 'data/input/DATA_POSTULANTE_DESARROLLADOR.xlsx'
    output_file = 'data/output/DATA_DEPURADO.xlsx'
    
    # Verificar que existe el archivo de entrada
    if not os.path.exists(input_file):
        print(f"ERROR: No se encuentra el archivo {input_file}")
        return
    
    print(f"\n1. Leyendo archivo Excel: {input_file}")
    
    # Leer las 3 pestañas
    try:
        df_cliente_original = pd.read_excel(input_file, sheet_name='CLIENTE')
        df_telefono_original = pd.read_excel(input_file, sheet_name='TELEFONOS')
        df_correo_original = pd.read_excel(input_file, sheet_name='CORREOS')
        print("   ✓ Archivo leído correctamente")
    except Exception as e:
        print(f"   ERROR al leer el archivo: {str(e)}")
        return
    
    print(f"\n2. Procesando datos...")
    print("-" * 70)
    
    # Procesar cada pestaña
    df_cliente_limpio = procesar_cliente(df_cliente_original)
    print()
    df_telefono_limpio = procesar_telefono(df_telefono_original)
    print()
    df_correo_limpio = procesar_correo(df_correo_original)
    
    print("-" * 70)
    
    # Resumen de procesamiento
    print(f"\n3. Resumen de procesamiento:")
    print(f"   CLIENTE:  {len(df_cliente_original)} → {len(df_cliente_limpio)} registros")
    print(f"   TELEFONO: {len(df_telefono_original)} → {len(df_telefono_limpio)} registros")
    print(f"   CORREO:   {len(df_correo_original)} → {len(df_correo_limpio)} registros")
    
    # Crear directorio output si no existe
    os.makedirs('data/output', exist_ok=True)
    
    # Exportar a Excel
    print(f"\n4. Exportando datos depurados a Excel: {output_file}")
    try:
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            df_cliente_limpio.to_excel(writer, sheet_name='CLIENTE_DEPURADO', index=False)
            df_telefono_limpio.to_excel(writer, sheet_name='TELEFONO_DEPURADO', index=False)
            df_correo_limpio.to_excel(writer, sheet_name='CORREO_DEPURADO', index=False)
        print("   ✓ Excel exportado correctamente")
    except Exception as e:
        print(f"   ERROR al exportar Excel: {str(e)}")
        return
    
    # Conectar a MySQL y cargar datos
    print(f"\n5. Conectando a MySQL y cargando datos...")
    print("-" * 70)
    
    try:
        db = DatabaseManager()
        
        # Esperar a que MySQL esté listo
        max_intentos = 30
        for intento in range(max_intentos):
            try:
                db.create_database_and_tables()
                break
            except Exception as e:
                if intento < max_intentos - 1:
                    print(f"   Esperando a MySQL... (intento {intento + 1}/{max_intentos})")
                    time.sleep(2)
                else:
                    raise e
        
        # Cargar datos
        db.cargar_datos(df_cliente_limpio, df_telefono_limpio, df_correo_limpio)
        
        # Verificar carga
        db.verificar_carga()
        
        print("-" * 70)
        
    except Exception as e:
        print(f"   ERROR en base de datos: {str(e)}")
        return
    
    print("\n" + "=" * 70)
    print("PROCESO COMPLETADO EXITOSAMENTE")
    print("=" * 70)
    print(f"\nArchivos generados:")
    print(f"  - Excel depurado: {output_file}")
    print(f"  - Datos cargados en MySQL (tablas: cliente, telefono, correo)")
    print()

if __name__ == "__main__":
    main()