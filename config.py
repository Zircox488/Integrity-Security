"""
Configuración de la base de datos para el Sistema de Reportes de Sucesos
Integrity Security - Sistema de Seguridad Ciudadana (proyecto)

Este archivo contiene la configuración de conexión a la base de datos MySQL
que utiliza la aplicación Flask.
"""

# Configuración de conexión a la base de datos MySQL
db_config = {
    'MYSQL_HOST': 'localhost',      # Host de la base de datos
    'MYSQL_USER': 'root',           # Usuario de la base de datos
    'MYSQL_PASSWORD': '',           # Contraseña del usuario (vacía para desarrollo local)
    'MYSQL_DB': 'Integrity_Security'  # Nombre de la base de datos
}

# Notas de configuración:
# - MYSQL_HOST: Dirección del servidor MySQL (localhost para desarrollo local)
# - MYSQL_USER: Usuario con permisos de acceso a la base de datos
# - MYSQL_PASSWORD: Contraseña del usuario (dejar vacía si no tiene contraseña)
# - MYSQL_DB: Nombre de la base de datos que contiene las tablas del sistema

