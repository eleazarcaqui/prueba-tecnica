<?php

header("Content-Type: application/json; charset=UTF-8");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET");
header("Access-Control-Allow-Headers: Content-Type, API-Key");

require_once '../config/database.php';
require_once '../utils/sunat.php';
require_once '../utils/security.php';

if (!Security::verificarAPIKey()) {
    http_response_code(401);
    echo json_encode([
        'error' => true,
        'mensaje' => 'API Key inválida o no proporcionada'
    ]);
    exit();
}

// Obtener parámetros
$dni = isset($_GET['dni']) ? trim($_GET['dni']) : '';

if (empty($dni)) {
    http_response_code(400);
    echo json_encode([
        'error' => true,
        'mensaje' => 'El parámetro DNI es requerido'
    ]);
    exit();
}

// Validar formato de DNI (8 dígitos)
if (!preg_match('/^\d{8}$/', $dni)) {
    http_response_code(400);
    echo json_encode([
        'error' => true,
        'mensaje' => 'El DNI debe tener 8 dígitos'
    ]);
    exit();
}

try {
    $database = new Database();
    $db = $database->getConnection();

    // Consultar datos del cliente
    $query = "SELECT DOCUMENTO, PATERNO, MATERNO, NOMBRES, NACIMIENTO, 
                     DIRECCION, GENERO, ESTADO_CIVIL, DEUDA, PRODUCTO
              FROM cliente 
              WHERE DOCUMENTO = :dni";
    
    $stmt = $db->prepare($query);
    $stmt->bindParam(':dni', $dni);
    $stmt->execute();

    $cliente = $stmt->fetch(PDO::FETCH_ASSOC);

    if (!$cliente) {
        http_response_code(404);
        echo json_encode([
            'error' => true,
            'mensaje' => 'Cliente no encontrado'
        ]);
        exit();
    }

    // Consultar teléfonos (solo celulares)
    $query_tel = "SELECT TELEFONO, TIPO, ORIGEN, FECHA_ACTUALIZACION 
                  FROM telefono 
                  WHERE DOCUMENTO = :dni AND TIPO = 'CELULAR'";
    
    $stmt_tel = $db->prepare($query_tel);
    $stmt_tel->bindParam(':dni', $dni);
    $stmt_tel->execute();
    $telefonos = $stmt_tel->fetchAll(PDO::FETCH_ASSOC);

    // Consultar correos
    $query_correo = "SELECT CORREO 
                     FROM correo 
                     WHERE DOCUMENTO = :dni";
    
    $stmt_correo = $db->prepare($query_correo);
    $stmt_correo->bindParam(':dni', $dni);
    $stmt_correo->execute();
    $correos = $stmt_correo->fetchAll(PDO::FETCH_ASSOC);

    // Obtener tipo de cambio de SUNAT
    $sunat = new SunatService();
    $tipoCambio = $sunat->obtenerTipoCambio();

    // Calcular deuda en soles
    $deuda_original = floatval($cliente['DEUDA'] ?? 0);
    $deuda_soles = null;
    $tipo_cambio_venta = null;

    if ($tipoCambio['success']) {
        $tipo_cambio_venta = floatval($tipoCambio['venta']);
        $deuda_soles = round($deuda_original * $tipo_cambio_venta, 2);
    }

    // Construir respuesta
    $response = [
        'success' => true,
        'data' => [
            'cliente' => [
                'documento' => $cliente['DOCUMENTO'],
                'nombres_completos' => trim(
                    ($cliente['NOMBRES'] ?? '') . ' ' . 
                    ($cliente['PATERNO'] ?? '') . ' ' . 
                    ($cliente['MATERNO'] ?? '')
                ),
                'nombres' => $cliente['NOMBRES'] ?? '',
                'apellido_paterno' => $cliente['PATERNO'] ?? '',
                'apellido_materno' => $cliente['MATERNO'] ?? '',
                'fecha_nacimiento' => $cliente['NACIMIENTO'] ?? null,
                'direccion' => $cliente['DIRECCION'] ?? null,
                'genero' => $cliente['GENERO'] ?? null,
                'estado_civil' => $cliente['ESTADO_CIVIL'] ?? null,
                'producto' => $cliente['PRODUCTO'] ?? null
            ],
            'deuda' => [
                'original' => [
                    'monto' => $deuda_original,
                    'moneda' => 'USD'
                ],
                'soles' => [
                    'monto' => $deuda_soles,
                    'moneda' => 'PEN',
                    'tipo_cambio' => $tipo_cambio_venta,
                    'fecha_tipo_cambio' => $tipoCambio['fecha'] ?? null
                ],
                'tipo_cambio_disponible' => $tipoCambio['success']
            ],
            'telefonos' => array_map(function($tel) {
                return [
                    'numero' => $tel['TELEFONO'],
                    'tipo' => $tel['TIPO'],
                    'origen' => $tel['ORIGEN'] ?? null,
                    'fecha_actualizacion' => $tel['FECHA_ACTUALIZACION'] ?? null
                ];
            }, $telefonos),
            'correos' => array_map(function($correo) {
                return $correo['CORREO'];
            }, $correos)
        ],
        'timestamp' => date('Y-m-d H:i:s')
    ];

    http_response_code(200);
    echo json_encode($response, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);

} catch (Exception $e) {
    error_log("Error en API: " . $e->getMessage());
    http_response_code(500);
    echo json_encode([
        'error' => true,
        'mensaje' => 'Error interno del servidor',
        'detalle' => $e->getMessage()
    ]);
}
?>