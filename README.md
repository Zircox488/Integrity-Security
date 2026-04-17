# Integrity Security - Sistema de Seguridad Ciudadana (Bogotá)

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Flask](https://img.shields.io/badge/Flask-v2.x-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg)

Integrity Security es una aplicación web diseñada para mejorar la seguridad ciudadana en Bogotá, permitiendo a los habitantes reportar sucesos de manera colaborativa y verificada. El sistema centraliza el reporte, la validación por autoridades y el seguimiento de incidentes.

## Funcionalidades Principales

### Para Ciudadanos
- **Reporte Georreferenciado:** Registro de sucesos con ubicación exacta en mapa, categorías (Robo, Violencia, Accidentes, etc.) y descripción.
- **Seguimiento en Tiempo Real:** Visualización del estado de sus reportes (Pendiente, Validado, Rechazado).
- **Notificaciones:** Alertas automáticas cuando un administrador actualiza el estado de un reporte.
- **Mapa de Sucesos:** Visualización de los incidentes más recientes en la zona.

### Para Administradores y el Super Administrador
- **Superadministrador (ID=1)**: Es la cuenta raíz del sistema. Posee facultades exclusivas para gestionar la nómina de usuarios, inactivar cuentas y es el único autorizado para dar de alta a nuevos administradores en la plataforma. Su cuenta es permanente y no puede ser dada de baja desde la interfaz de usuario para garantizar la continuidad operativa de Integrity Security.
- **Panel de Validación:** Módulo para aprobar o rechazar reportes ciudadanos con justificación técnica.
- **Gestión de Seguimientos:** Creación de operativos o reuniones vinculadas a sucesos específicos.
- **Estadísticas Dinámicas:** Gráficos de actividad de los últimos 7 y 30 días, y distribución por categorías.
- **Control de Usuarios:** Gestión y moderación de cuentas activas.

## Stack Tecnológico
- **Backend:** Python con Flask.
- **Base de Datos:** MySQL (con soporte para vistas y tipos ENUM).
- **Seguridad:** Hasheo de contraseñas con Werkzeug y protección contra caché de sesión.
- **Frontend:** Jinja2 Templates con integración de mapas interactivos.

## Estructura del Proyecto
- `app.py`: Aplicación principal y rutas.
- `config.py`: Configuración de conexión a base de datos.
- `database.sql`: Scripts SQL para la creación del esquema `Integrity_Security`.
- `templates/`: Archivos HTML para la interfaz de usuario.

## Instalación

1. **Clonar el repositorio**:
   ```bash
   git clone [https://github.com/Zircox488/Integrity_Security.git](https://github.com/Zircox488/Integrity_Security.git)
   cd Integrity_Security
2. **Configurar el entorno virtual**:
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
3. **Instalar dependencias**:
    pip install -r requirements.txt
4. **Configurar la Base de Datos**:
    Importa el archivo .sql en tu servidor MySQL y actualiza las credenciales en config.py.
5. **Ejecutar la aplicación**:
    python app.py

Equipo de Desarrollo
Dylan, Juan Pablo, John, Daniel.