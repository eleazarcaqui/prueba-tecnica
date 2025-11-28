<?php

class SunatService {
    private $url = 'https://www.sunat.gob.pe/a/txt/tipoCambio.txt';
    private $timeout = 5; // segundos

    /**
     * Obtiene el tipo de cambio del día desde SUNAT
     * @return array Array con success, compra, venta, fecha
     */
    public function obtenerTipoCambio() {
        try {
            // Configurar contexto para timeout
            $context = stream_context_create([
                'http' => [
                    'timeout' => $this->timeout,
                    'ignore_errors' => true
                ]
            ]);

            // Obtener contenido
            $contenido = @file_get_contents($this->url, false, $context);

            if ($contenido === false) {
                error_log("SUNAT: No se pudo conectar al servicio de tipo de cambio");
                return [
                    'success' => false,
                    'error' => 'No se pudo conectar al servicio de SUNAT',
                    'compra' => null,
                    'venta' => null,
                    'fecha' => null
                ];
            }

            $lineas = explode("\n", trim($contenido));
            
            if (count($lineas) < 1) {
                error_log("SUNAT: Formato de respuesta inválido");
                return [
                    'success' => false,
                    'error' => 'Formato de respuesta inválido',
                    'compra' => null,
                    'venta' => null,
                    'fecha' => null
                ];
            }

            // Tomar la primera línea (tipo de cambio del día)
            $datos = explode('|', $lineas[0]);

            if (count($datos) < 3) {
                error_log("SUNAT: Formato de datos incorrecto");
                return [
                    'success' => false,
                    'error' => 'Formato de datos incorrecto',
                    'compra' => null,
                    'venta' => null,
                    'fecha' => null
                ];
            }

            $fecha = trim($datos[0]);
            $compra = floatval(str_replace(',', '.', trim($datos[1])));
            $venta = floatval(str_replace(',', '.', trim($datos[2])));

            // Validar que los valores sean coherentes
            if ($compra <= 0 || $venta <= 0) {
                error_log("SUNAT: Valores de tipo de cambio inválidos");
                return [
                    'success' => false,
                    'error' => 'Valores inválidos en tipo de cambio',
                    'compra' => null,
                    'venta' => null,
                    'fecha' => null
                ];
            }

            return [
                'success' => true,
                'compra' => $compra,
                'venta' => $venta,
                'fecha' => $fecha,
                'error' => null
            ];

        } catch (Exception $e) {
            error_log("SUNAT: Excepción al obtener tipo de cambio - " . $e->getMessage());
            return [
                'success' => false,
                'error' => 'Error al procesar tipo de cambio: ' . $e->getMessage(),
                'compra' => null,
                'venta' => null,
                'fecha' => null
            ];
        }
    }

    /**
     * Obtiene un tipo de cambio por defecto (fallback)
     * @return array
     */
    public function obtenerTipoCambioPorDefecto() {
        return [
            'success' => false,
            'compra' => 3.75,
            'venta' => 3.76,
            'fecha' => date('d/m/Y'),
            'error' => 'Usando tipo de cambio por defecto'
        ];
    }
}
?>