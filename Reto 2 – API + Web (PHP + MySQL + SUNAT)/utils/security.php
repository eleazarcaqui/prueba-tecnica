<?php
/**
 * Utilidades de seguridad
 */

class Security {
    
    /**
     * Verifica que el API Key sea válido
     * @return bool
     */
    public static function verificarAPIKey() {
        $api_key_esperada = getenv('API_KEY') ?: 'mi_clave_secreta_2025';
        
        // Obtener API Key del header
        $headers = getallheaders();
        $api_key_recibida = isset($headers['API-Key']) ? $headers['API-Key'] : 
                           (isset($headers['Api-Key']) ? $headers['Api-Key'] : null);
        
        // Verificar si coincide
        return $api_key_recibida === $api_key_esperada;
    }

    /**
     * Sanitiza un input para prevenir XSS
     * @param string $input
     * @return string
     */
    public static function sanitizeInput($input) {
        return htmlspecialchars(strip_tags(trim($input)), ENT_QUOTES, 'UTF-8');
    }

    /**
     * Valida formato de DNI
     * @param string $dni
     * @return bool
     */
    public static function validarDNI($dni) {
        return preg_match('/^\d{8}$/', $dni);
    }
}
?>