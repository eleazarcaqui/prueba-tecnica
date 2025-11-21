import pandas as pd
import sys
from pathlib import Path

from config import (
    DB_CONFIG, INPUT_FILE, OUTPUT_FILE,
    SHEET_CLIENTE, SHEET_TELEFONOS, SHEET_CORREO
)
from processors.cliente_processor import procesar_cliente
from processors.telefono_processor import procesar_telefono
from processors.correo_processor import procesar_correo
from utils.database import (
    conectar_mysql, crear_tablas, cargar_dataframe_a_mysql, limpiar_tablas
)

def main():
    """
    Proceso principal de ETL.
    """
    print("\n" + "="*60)
    print(" RETO 1 - PROCESAMIENTO DE EXCEL Y CARGA A MYSQL")
    print("="*60)
    
    try:
        print(f"\n1. Verificando archivo de entrada...")
        if not Path(INPUT_FILE).exists():
            print(f"✗ ERROR: No se encontró el archivo {INPUT_FILE}")
            print(f"  Por favor, coloca tu archivo Excel en: data/input/datos.xlsx")
            sys.exit(1)
        
        print(f"✓ Archivo encontrado: {INPUT_FILE}")
  
        print(f"\n2. Leyendo archivo Excel...")
        try:
            excel_file = pd.ExcelFile(INPUT_FILE)
            print(f"✓ Archivo leído correctamente")
            print(f"  Pestañas disponibles: {excel_file.sheet_names}")
        except Exception as e:
            print(f"✗ ERROR al leer el archivo: {e}")
            sys.exit(1)
    
        print(f"\n3. Procesando datos...")
 
        try:
            df_cliente = pd.read_excel(excel_file, sheet_name=SHEET_CLIENTE)
            df_cliente_limpio = procesar_cliente(df_cliente)
        except Exception as e:
            print(f"✗ ERROR al procesar CLIENTE: {e}")
            sys.exit(1)

        try:
            df_telefono = pd.read_excel(excel_file, sheet_name=SHEET_TELEFONOS)
            df_telefono_limpio = procesar_telefono(df_telefono)
        except Exception as e:
            print(f"✗ ERROR al procesar TELEFONOS: {e}")
            sys.exit(1)
        try:
            df_correo = pd.read_excel(excel_file, sheet_name=SHEET_CORREO)
            df_correo_limpio = procesar_correo(df_correo)
        except Exception as e:
            print(f"✗ ERROR al procesar CORREOS: {e}")
            sys.exit(1)
        print(f"\n4. Exportando datos depurados a Excel...")
        try:
            with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
                df_cliente_limpio.to_excel(writer, sheet_name='CLIENTE_DEPURADO', index=False)
                df_telefono_limpio.to_excel(writer, sheet_name='TELEFONOS_DEPURADO', index=False)
                df_correo_limpio.to_excel(writer, sheet_name='CORREO_DEPURADO', index=False)
            
            print(f"✓ Archivo exportado: {OUTPUT_FILE}")
        except Exception as e:
            print(f"✗ ERROR al exportar Excel: {e}")
            sys.exit(1)
        print(f"\n5. Conectando a MySQL...")
        try:
            conexion = conectar_mysql(DB_CONFIG)
        except Exception as e:
            print(f"✗ ERROR al conectar a MySQL: {e}")
            sys.exit(1)
        print(f"\n6. Creando tablas en MySQL...")
        try:
            crear_tablas(conexion)
        except Exception as e:
            print(f"✗ ERROR al crear tablas: {e}")
            conexion.close()
            sys.exit(1)
        print(f"\n7. Limpiando tablas existentes...")
        try:
            limpiar_tablas(conexion)
        except Exception as e:
            print(f"⚠ ADVERTENCIA al limpiar tablas: {e}")

        print(f"\n8. Cargando datos a MySQL...")
        
        try:
            df_cliente_carga = df_cliente_limpio[['DOCUMENTO', 'FECHA_NACIMIENTO', 'GENERO']].copy()
            df_cliente_carga.columns = ['documento', 'fecha_nacimiento', 'genero']
            cargar_dataframe_a_mysql(df_cliente_carga, 'cliente', conexion)

            df_telefono_carga = df_telefono_limpio[['DOCUMENTO', 'TELEFONOS']].copy()
            if 'FECHA_ACTUALIZACION' in df_telefono_limpio.columns:
                df_telefono_carga['FECHA_ACTUALIZACION'] = df_telefono_limpio['FECHA_ACTUALIZACION']
                df_telefono_carga.columns = ['documento', 'telefonos', 'fecha_actualizacion']
            else:
                df_telefono_carga.columns = ['documento', 'telefonos']
            cargar_dataframe_a_mysql(df_telefono_carga, 'telefonos', conexion)
            
            df_correo_carga = df_correo_limpio[['DOCUMENTO', 'CORREO']].copy()
            df_correo_carga.columns = ['documento', 'correo']
            cargar_dataframe_a_mysql(df_correo_carga, 'correo', conexion)
            
        except Exception as e:
            print(f"✗ ERROR al cargar datos: {e}")
            conexion.close()
            sys.exit(1)
    
        conexion.close()
        print(f"\n✓ Conexión a MySQL cerrada")
        
        print("\n" + "="*60)
        print(" PROCESO COMPLETADO EXITOSAMENTE")
        print("="*60)
        print(f"\nResumen de registros procesados:")
        print(f"  • CLIENTE:  {len(df_cliente_limpio)} registros")
        print(f"  • TELEFONOS: {len(df_telefono_limpio)} registros")
        print(f"  • CORREOS:   {len(df_correo_limpio)} registros")
        print(f"\nArchivo de salida: {OUTPUT_FILE}")
        print(f"Datos cargados en MySQL: Base de datos '{DB_CONFIG['database']}'")
        print("\n" + "="*60)
        
    except KeyboardInterrupt:
        print("\n\n✗ Proceso interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR INESPERADO: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()