# Sistema RETO 2 – API + Web (PHP + MySQL + SUNAT)

## Descripción

El **Reto 2** es un sistema de consulta de clientes que obtiene información desde la base de datos del **Reto 1** y la presenta en una interfaz web.  
Incluye:

- Consulta de clientes por DNI.
- Visualización de deuda en USD y PEN.
- Información de teléfonos y correos electrónicos.
- Validación mediante API Key.

> ⚠️ **Importante:** Este sistema depende del **Reto 1**. Debe estar levantado y funcionando para que la API de Reto 2 pueda consultar los datos correctamente.

---

## Requisitos Previos

- Docker y Docker Compose instalados.
- Reto 1 funcionando en contenedores (`mysql_reto1` accesible desde la red `reto1_network`).

---

## Configuración

1. Clonar el repositorio:

```bash
git clone <url-del-repositorio>
cd "Reto 2 – API + Web (PHP + MySQL + SUNAT)"


Levantar los contenedores

Ejecutar:

bash 
docker-compose up --build


Esto levantará:

php-apache → Servidor PHP + Apache para el frontend y API.

dummy_mysql → Truco para depends_on que asegura que la red exista.

La API de Reto 2 se conecta directamente a la base de datos del Reto 1, por lo que no se levanta un contenedor MySQL nuevo.

Uso

Abrir el navegador en:

http://localhost:8081/index.html


Ingresar un DNI válido de 8 dígitos en el formulario y hacer clic en Buscar Cliente.

Los datos se mostrarán en la página:

Información general del cliente.

Deuda en USD y PEN (tipo de cambio actual desde SUNAT si disponible).

Teléfonos y correos electrónicos registrados.


Notas

La API valida las solicitudes mediante la API Key proporcionada en docker-compose.yml.

Para producción, se recomienda manejar la API Key desde el backend y no exponerla en el frontend.

Si el navegador muestra errores como Unexpected token '<', asegúrate de acceder al index.html a través del contenedor PHP/Apache, no directamente desde Live Server o el sistema de archivos local.