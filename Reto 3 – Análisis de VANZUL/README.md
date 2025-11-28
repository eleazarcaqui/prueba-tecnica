# Reto 3 – Análisis de requerimientos y flujo: Proyecto VANZUL

## 1. Descripción del Proyecto
VANZUL se dedica a comprar deudas de diferentes entidades bancarias y asignarlas a estudios de cobranzas.  
Se desea automatizar el **registro de pagos de clientes** provenientes de múltiples fuentes (bancos y billeteras digitales) para reducir errores, duplicidades y retrasos en la asignación.

---

## 2. Requerimientos Funcionales

1. **Registro de pagos:**
   - **Cuenta corriente:**  
     - Pagos sin identificación de DNI.  
     - La asociación al cliente será manual: revisión de montos, fechas, referencias.
   - **Cuenta de recaudo:**  
     - Pagos con DNI ingresado.  
     - La asociación al cliente será automática.
   - **Billeteras digitales (PLIN, YAPE, etc.):**  
     - Pagos con número de celular u otra referencia.  
     - Asociación automática si se identifica el cliente; caso contrario, manual.

2. **Consolidación de datos:**
   - Todos los pagos se registran en una **base de datos central**.
   - Se evitan duplicidades mediante reglas de validación (monto + fecha + referencia).

3. **Gestión de pagos no identificados:**
   - Se asignan a una **“bandeja de pagos no identificados”**.
   - Se notifican automáticamente a los estudios de cobranzas vía correo electrónico.
   - Se registra la resolución de cada pago una vez que se confirme la asociación.

4. **Notificaciones:**
   - Alertas automáticas a los estudios de cobranzas cuando existan pagos no identificados.
   - Confirmaciones cuando los pagos se resuelvan correctamente.

---

## 3. Requerimientos No Funcionales

| Requerimiento           | Detalle |
|-------------------------|---------|
| Rendimiento             | Procesar hasta 10,000 pagos diarios sin retrasos. |
| Disponibilidad          | Sistema operativo 24/7, con mantenimiento programado. |
| Integridad de datos     | Evitar duplicidades y pérdida de información. |
| Seguridad               | Acceso controlado a información sensible. |
| Trazabilidad y auditoría| Registro de quién realizó cada acción y cuándo. |

---

## 4. Flujo de Proceso

### Descripción General
1. Se reciben archivos/datos de bancos y billeteras digitales.
2. El sistema intenta **asociar automáticamente** los pagos al cliente:
   - Por DNI (Cuenta de recaudo)
   - Por número de celular o referencia (Billeteras digitales)
3. Los pagos **no identificados** se envían a la bandeja de revisión manual.
4. Se notifican por correo electrónico a los estudios de cobranzas.
5. Los estudios revisan y envían vouchers si es necesario.
6. Se confirma la asociación y se actualiza el estado de la deuda.
7. Se genera carta de no adeudo cuando corresponda.

### Diagrama – Flujo de pagos (Proyecto VANZUL)

El siguiente diagrama ilustra el flujo completo de recepción y gestión de pagos de clientes, incluyendo asociación automática, pagos no identificados y notificaciones a los estudios de cobranzas.

> **Nota:** El diagrama fue elaborado en draw.io.

![Diagrama ](https://drive.google.com/file/d/17hOz73TLPQD66TLPZaYIJtz5UCI23dI8/view?usp=sharing)

**Flujo resumido:**
- Inicio → Recepción de pagos de bancos y billeteras →  
  - Asociación automática → Pago identificado → Actualización de deuda → Fin  
  - Pago no identificado → Notificación al estudio → Revisión manual → Confirmación → Actualización deuda → Fin


## 5. Consolidación y Automatización

**Componentes propuestos:**
- Módulo de importación de pagos (archivos CSV, Excel, API bancaria)
- Motor de reglas para asociación automática de pagos
- Bandeja de pagos no identificados para revisión manual
- Módulo de notificaciones por correo electrónico
- Módulo de conciliación y registro de resoluciones

**Automatización:**
- Asociación automática cuando se tiene información suficiente.
- Notificaciones automáticas para pagos no identificados.
- Validaciones para evitar duplicados y errores en asociación.

**Controles propuestos:**
- Reglas de validación para evitar pagos duplicados.
- Confirmación manual en caso de pagos ambiguos.
- Registro de auditoría completo (quién revisó, aprobó o reasoció el pago).

---

## 6. Propuesta de Base de Datos
Tablas sugeridas:  

- **clientes** (id_cliente, nombre, dni, celular, etc.)  
- **pagos** (id_pago, fuente, monto, fecha, referencia, id_cliente, estado)  
- **pagos_no_identificados** (id_pago, motivo, fecha_alerta, id_estudio)  
- **notificaciones** (id_notificacion, id_pago, destinatario, fecha_envio, estado)  
