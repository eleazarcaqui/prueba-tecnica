<?php
class Database {
    private $host;
    private $db_name;
    private $username;
    private $password;
    private $conn;

    public function __construct() {
        $this->host = getenv('DB_HOST') ?: 'mysql_reto1';
        $this->db_name = getenv('DB_NAME') ?: 'reto1_db';
        $this->username = getenv('DB_USER') ?: 'reto_user';
        $this->password = getenv('DB_PASSWORD') ?: 'reto_pass';
    }

    public function getConnection() {
        try {
            $this->conn = new PDO(
                "mysql:host={$this->host};dbname={$this->db_name}",
                $this->username,
                $this->password
            );
            $this->conn->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        } catch (PDOException $e) {
            error_log("Error de conexión: " . $e->getMessage());
            exit("No se pudo conectar a la base de datos");
        }
        return $this->conn;
    }
}
?>
