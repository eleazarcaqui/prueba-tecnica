# RETO 1 - Procesamiento de Excel y Carga a MySQL

Este proyecto procesa un archivo Excel con información de clientes, teléfonos y correos, aplicando reglas de limpieza y validación específicas, y carga los datos depurados en una base de datos MySQL.


### CLIENTE
- **DOCUMENTO**: Normalizado a 8 caracteres con ceros a la izquierda
- **FECHA_NACIMIENTO**: Convertido a formato YYYY-MM-DD
- **GENERO**: 
  - 1 → Masculino
  - 0 → Femenino
  - Si está vacío, se intenta inferir del primer nombre usando una lista de nombres comunes peruanos

### TELEFONO
- **DOCUMENTO**: Normalizado a 8 caracteres con ceros a la izquierda
- **TELEFONO**: Solo se conservan celulares válidos de Perú (9 dígitos que empiezan con 9)
- **TIPO**: Solo registros con TIPO = "CELULAR"
- **FECHA_ACTUALIZACION**: Convertido de formato YYYY-MM a YYYY-MM-01 (primer día del mes)

### CORREO
- **DOCUMENTO**: Normalizado a 8 caracteres con ceros a la izquierda
- **CORREO**: Validación de formato de email básico
- Eliminación de registros con correo vacío
- Eliminación de duplicados por combinación DOCUMENTO + CORREO

## Requisitos Previos

- Docker
- Docker Compose

## Instrucciones de Uso

### 1. Preparar el archivo de entrada

Coloca tu archivo Excel en la carpeta `data/input/` con el nombre `DATA_POSTULANTE_DESARROLLADOR.xlsx`

### 2. Construir y levantar los contenedores

```bash
docker-compose up --build
```

Este comando:
- Construye la imagen de Python con todas las dependencias
- Levanta un contenedor MySQL
- Ejecuta el proceso de limpieza y carga

### 3. Ver los resultados

El proceso generará:
- **Excel depurado**: `data/output/DATA_DEPURADO.xlsx` con 3 pestañas:
  - CLIENTE_DEPURADO
  - TELEFONO_DEPURADO
  - CORREO_DEPURADO

- **Datos en MySQL**: 3 tablas en la base de datos `reto_db`:
  - `cliente`
  - `telefono`
  - `correo`

### 4. Conectarse a MySQL (opcional)

Para verificar los datos en MySQL:

```bash
docker exec -it reto_mysql mysql -u root -proot reto_db
```

Luego puedes ejecutar consultas SQL:

```sql
SELECT COUNT(*) FROM cliente;
SELECT COUNT(*) FROM telefono;
SELECT COUNT(*) FROM correo;

SELECT * FROM cliente LIMIT 10;
```

### 5. Detener los contenedores

```bash
docker-compose down
```

Para eliminar también los volúmenes (datos de MySQL):

```bash
docker-compose down -v
```

## Ejecución Manual del Proceso

Si necesitas ejecutar el proceso nuevamente sin reconstruir:

```bash
docker-compose run --rm app python main.py
```

## Variables de Entorno

Las siguientes variables pueden configurarse en `docker-compose.yml`:

- `MYSQL_HOST`: Host de MySQL (default: mysql)
- `MYSQL_PORT`: Puerto de MySQL (default: 3306)
- `MYSQL_USER`: Usuario de MySQL (default: root)
- `MYSQL_PASSWORD`: Contraseña de MySQL (default: root)
- `MYSQL_DATABASE`: Nombre de la base de datos (default: reto_db)

## Logs y Depuración

El proceso muestra logs detallados con:
- Cantidad de registros iniciales y finales por cada pestaña
- Registros eliminados por cada regla de validación
- Confirmación de carga exitosa a MySQL

## Lógica de Inferencia de Género

Cuando el campo GENERO está vacío, el sistema intenta inferir el género usando el primer nombre del cliente, comparándolo con listas de nombres masculinos y femeninos comunes en Perú:

- **Nombres masculinos**: Juan, Carlos, José, Luis, Miguel, Mario, etc.
- **Nombres femeninos**: María, Rosa, Carmen, Ana, Julia, Karina, etc.

Si no se puede inferir, se marca como "No Definido".

## Validaciones Implementadas

### Celulares de Perú
- 9 dígitos
- Primer dígito debe ser 9
- Solo números

### Correos Electrónicos
- Formato básico: `usuario@dominio.ext`
- Debe contener @ y punto
- No permite espacios

## Tecnologías Utilizadas

- Python 3.11
- pandas: Procesamiento de datos
- openpyxl: Lectura y escritura de Excel
- SQLAlchemy + PyMySQL: Conexión a MySQL
- Docker & Docker Compose: Contenedorización

## Autor

Desarrollado para el Reto 1 de Procesamiento de Datos