"""
Aplicación Flask para el Sistema de Reportes de Sucesos de Bogotá
Integrity Security - Sistema de Seguridad Ciudadana

Este módulo contiene la aplicación principal Flask que maneja:
- Autenticación de usuarios
- Gestión de sucesos y reportes
- Sistema de notificaciones
- Panel de administración
- Estadísticas y seguimientos
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response, jsonify
from flask_mysqldb import MySQL
from config import db_config
from functools import wraps
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

# Inicialización de la aplicación Flask
app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Clave secreta para sesiones (contraseña de produccion)

# Configuración de la base de datos MySQL
app.config.update(db_config)
mysql = MySQL(app)

# Configuración para evitar caché en todas las rutas
# Esto asegura que los usuarios siempre vean la información más reciente
@app.after_request
def add_header(response):
    """Agrega headers para evitar el caché en todas las respuestas"""
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# RUTAS PÚBLICAS (No requieren autenticación)

@app.route('/somos')
def somos():
    """
    Página 'Acerca de Nosotros' - Información sobre el proyecto
    Accesible sin autenticación
    """
    usuario = session.get('nombre')  # Obtiene el nombre del usuario (si está logueado)
    return render_template('somos.html', usuario=usuario)

@app.route('/')
def home():
    """Redirige la página principal a la página 'Somos'"""
    return redirect(url_for('somos'))

# SISTEMA DE AUTENTICACIÓN

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Maneja el proceso de inicio de sesión
    GET: Muestra el formulario de login
    POST: Valida las credenciales y crea la sesión
    """
    if request.method == 'POST':
        correo = request.form['correo']
        clave = request.form['clave']
        
        # Consulta a la base de datos para validar credenciales
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM Usuarios WHERE Correo=%s AND Estado='Activo'", (correo,))
        user = cur.fetchone()
        
        # Verifica la contraseña hasheada
        if user and check_password_hash(user[4], clave):  # user[4] es la columna Contraseña
            # Crea la sesión del usuario
            session['id'] = user[0]      # ID del usuario
            session['nombre'] = user[1]  # Nombre del usuario
            session['rol'] = user[5]     # Rol del usuario (Usuario/Administrador)
            return redirect(url_for('principal'))
        else:
            flash('Credenciales incorrectas o usuario inactivo')
    
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    """
    Maneja el registro de nuevos usuarios
    GET: Muestra el formulario de registro
    POST: Crea el nuevo usuario en la base de datos
    
    Nota: Solo el administrador principal (ID=1) puede crear otros administradores
    """
    # Verifica si el usuario actual puede crear administradores
    puede_crear_admin = False
    if 'id' in session and session.get('rol') == 'Administrador' and session['id'] == 1:
        puede_crear_admin = True
    
    if request.method == 'POST':
        # Obtiene los datos del formulario
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        correo = request.form['correo']
        clave = request.form['clave']
        rol = request.form.get('rol', 'Usuario')  # Por defecto es 'Usuario'
        estado = 'Activo'
        
        # Validación de campos vacíos
        if not all([nombre, apellido, correo, clave]):
            flash('Por favor completa todos los campos.', 'error')
            return render_template('registro.html', puede_crear_admin=puede_crear_admin)
        
        # Hashea la contraseña para seguridad
        hashed_password = generate_password_hash(clave)
        
        # Inserta el nuevo usuario en la base de datos
        cur = mysql.connection.cursor()
        try:
            cur.execute("INSERT INTO Usuarios (Nombre, Apellido, Correo, Contraseña, Rol, Estado) VALUES (%s, %s, %s, %s, %s, %s)",
                        (nombre, apellido, correo, hashed_password, rol, estado))
            mysql.connection.commit()
            flash('Usuario registrado correctamente')
            
            # Redirige según el rol del usuario que está creando la cuenta
            if 'id' in session and session.get('rol') == 'Administrador' and session['id'] == 1:
                return redirect(url_for('principal'))
            else:
                return redirect(url_for('login'))
        except:
            mysql.connection.rollback()
            flash('Error: el correo ya está registrado.')
    
    return render_template('registro.html', puede_crear_admin=puede_crear_admin)

@app.route('/logout')
def logout():
    """Cierra la sesión del usuario y redirige al login"""
    session.clear()
    return redirect(url_for('login'))

# RUTAS PRINCIPALES (Requieren autenticación)

@app.route('/principal')
def principal():
    """
    Panel principal de la aplicación
    Muestra:
    - Mapa interactivo con sucesos recientes
    - Enlaces a funcionalidades principales
    - Información del usuario logueado
    """
    # Verifica que el usuario esté autenticado
    if 'id' not in session:
        return redirect(url_for('login'))
    
    # Obtiene los 5 sucesos más recientes para mostrar en el mapa
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT IdSuceso, Titulo, Descripcion, FechaHora, NombreCategoria, Direccion, Estado, Latitud, Longitud
        FROM Sucesos 
        WHERE Estado != 'rechazado' 
        ORDER BY FechaHora DESC 
        LIMIT 5
    """)
    sucesos = cur.fetchall()
    cur.close()
    
    # Filtra solo los sucesos que tienen coordenadas para el mapa
    sucesos_mapa = [
        {
            'id': s[0],
            'titulo': s[1],
            'lat': s[7],
            'lng': s[8],
            'categoria': s[4],
            'estado': s[6],
            'direccion': s[5]
        }
        for s in sucesos if s[7] and s[8]  # Solo sucesos con coordenadas válidas
    ]
    
    # Verifica si es el administrador principal para mostrar opciones especiales
    es_admin_1 = 'id' in session and session.get('rol') == 'Administrador' and session['id'] == 1
    
    return render_template('principal.html', 
                         sucesos=sucesos, 
                         usuario=session['nombre'], 
                         sucesos_mapa=sucesos_mapa, 
                         es_admin_1=es_admin_1)

# GESTIÓN DE SUCESOS

@app.route('/sucesos')
def listar_sucesos():
    """
    Lista todos los sucesos aprobados en el sistema
    Muestra una tabla con información detallada de cada suceso
    """
    # Validar que el usuario esté logueado
    if 'id' not in session:
        return redirect(url_for('login'))
    
    try:
        cur = mysql.connection.cursor()
        query = """
            SELECT 
                IdSuceso,
                Titulo, 
                Descripcion, 
                FechaHora,
                NombreCategoria,
                Direccion,
                Estado
            FROM Sucesos
            WHERE Estado != 'rechazado'  -- No mostrar sucesos rechazados
            ORDER BY FechaHora DESC
        """
        cur.execute(query)
        sucesos = cur.fetchall()
        cur.close()
        return render_template('sucesos.html', sucesos=sucesos, usuario=session['nombre'])
    except Exception as e:
        print(f"Error al obtener sucesos: {e}")
        flash('Error al cargar los sucesos. Por favor, inténtalo de nuevo.')
        return redirect(url_for('principal'))

@app.route('/reportar_suceso', methods=['GET', 'POST'])
def reportar_suceso():
    """
    Permite a los usuarios reportar nuevos sucesos
    GET: Muestra el formulario de reporte con mapa interactivo
    POST: Guarda el nuevo suceso en la base de datos
    """
    # Verifica autenticación
    if 'id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            titulo = request.form['titulo']
            descripcion = request.form['descripcion']
            categoria = request.form['categoria']
            direccion = request.form['direccion']
            latitud = request.form.get('latitud')
            longitud = request.form.get('longitud')
            
            # Usar fecha y hora actual del servidor para el reporte del suceso
            fecha_hora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            id_usuario = session['id']
            
            # Valores por defecto para un suceso nuevo
            id_validador = None  # Se asignará cuando un admin valide
            descripcion_validacion = None
            fecha_hora_validacion = None
            estado = 'pendiente'  # Estado inicial
            prioridad = 'sin clasificar'

            # Verificar que todos los campos requeridos estén presentes
            if not all([titulo, descripcion, categoria, direccion, latitud, longitud]):
                flash('Por favor complete todos los campos requeridos y seleccione la ubicación en el mapa.', 'error')
                return render_template('reportar_suceso.html', usuario=session['nombre'])

            # Insertar el nuevo suceso en la base de datos
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO Sucesos (
                    IdValidador, Titulo, Descripcion, DescripcionValidacion,
                    FechaHora, FechaHoraValidacion, Direccion, Estado,
                    NombreCategoria, Prioridad, IdUsuario, Latitud, Longitud
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                id_validador, titulo, descripcion, descripcion_validacion,
                fecha_hora, fecha_hora_validacion, direccion, estado,
                categoria, prioridad, id_usuario, latitud, longitud
            ))
            mysql.connection.commit()
            cur.close()
            flash('Suceso reportado correctamente', 'success')
            return redirect(url_for('listar_sucesos'))
        except Exception as e:
            print(f"Error al reportar suceso: {str(e)}")  # Para debugging
            mysql.connection.rollback()
            flash('Error al reportar el suceso. Por favor, inténtalo de nuevo.', 'error')
            return render_template('reportar_suceso.html', usuario=session['nombre'])
    
    return render_template('reportar_suceso.html', usuario=session['nombre'])

# SISTEMA DE NOTIFICACIONES

def crear_notificacion(id_usuario, mensaje):
    """
    Crea una nueva notificación para un usuario específico
    
    Args:
        id_usuario (int): ID del usuario que recibirá la notificación
        mensaje (str): Mensaje de la notificación
    """
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO notificaciones (IdUsuario, mensaje) VALUES (%s, %s)", (id_usuario, mensaje))
    mysql.connection.commit()
    cur.close()

def obtener_notificaciones(id_usuario):
    """
    Obtiene todas las notificaciones de un usuario
    
    Args:
        id_usuario (int): ID del usuario
        
    Returns:
        list: Lista de tuplas con las notificaciones
    """
    cur = mysql.connection.cursor()
    cur.execute("SELECT IdNotificacion, mensaje, leida, fecha_creacion FROM notificaciones WHERE IdUsuario = %s ORDER BY fecha_creacion DESC", (id_usuario,))
    notificaciones = cur.fetchall()
    cur.close()
    return notificaciones

def marcar_notificacion_leida(id_notificacion):
    """
    Marca una notificación como leída
    
    Args:
        id_notificacion (int): ID de la notificación a marcar
    """
    cur = mysql.connection.cursor()
    cur.execute("UPDATE notificaciones SET leida = 1 WHERE IdNotificacion = %s", (id_notificacion,))
    mysql.connection.commit()
    cur.close()

@app.route('/notificaciones')
def ver_notificaciones():
    """
    Muestra todas las notificaciones del usuario logueado
    """
    if 'id' not in session:
        return redirect(url_for('login'))
    notificaciones = obtener_notificaciones(session['id'])
    return render_template('notificaciones.html', notificaciones=notificaciones, usuario=session['nombre'])

@app.route('/notificacion/leida/<int:id_notificacion>')
def marcar_leida(id_notificacion):
    """
    Marca una notificación específica como leída y redirige a la lista
    """
    if 'id' not in session:
        return redirect(url_for('login'))
    marcar_notificacion_leida(id_notificacion)
    return redirect(url_for('ver_notificaciones'))

# PANEL DE ADMINISTRACIÓN

@app.route('/admin/validar_sucesos', methods=['GET', 'POST'])
def validar_sucesos():
    """
    Panel de administración para validar sucesos pendientes
    GET: Muestra lista de sucesos pendientes de validación
    POST: Actualiza el estado de un suceso (validado/rechazado)
    
    Solo accesible para administradores
    """
    # Solo administradores pueden acceder
    if 'id' not in session or session.get('rol') != 'Administrador':
        flash('Acceso restringido solo para administradores.', 'error')
        return redirect(url_for('principal'))

    cur = mysql.connection.cursor()
    if request.method == 'POST':
        # Obtener datos del formulario de validación
        id_suceso = request.form['id_suceso']
        descripcion_validacion = request.form['descripcion_validacion']
        prioridad = request.form['prioridad']
        nuevo_estado = request.form['estado']
        id_validador = session['id']
        
        # Solo establecer fecha de validación si el suceso es aprobado
        fecha_hora_validacion = None
        if nuevo_estado == 'validado':
            fecha_hora_validacion = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Actualizar el suceso en la base de datos
        cur.execute("""
            UPDATE Sucesos
            SET IdValidador=%s, DescripcionValidacion=%s, FechaHoraValidacion=%s, Prioridad=%s, Estado=%s
            WHERE IdSuceso=%s
        """, (id_validador, descripcion_validacion, fecha_hora_validacion, prioridad, nuevo_estado, id_suceso))
        mysql.connection.commit()
        
        # Crear notificación para el usuario que reportó el suceso
        cur.execute("SELECT IdUsuario, Titulo FROM Sucesos WHERE IdSuceso=%s", (id_suceso,))
        suceso = cur.fetchone()
        if suceso:
            id_usuario_reporta = suceso[0]
            titulo_suceso = suceso[1]
            mensaje = f'Su suceso "{titulo_suceso}" ha sido {nuevo_estado}.'
            crear_notificacion(id_usuario_reporta, mensaje)
        
        flash('Suceso validado/actualizado correctamente.', 'success')
        return redirect(url_for('validar_sucesos'))

    # Mostrar sucesos pendientes de validación
    cur.execute("""
        SELECT IdSuceso, Titulo, Descripcion, FechaHora, Direccion, Estado, NombreCategoria, Prioridad, DescripcionValidacion
        FROM Sucesos
        WHERE Estado = 'pendiente'
        ORDER BY FechaHora DESC
    """)
    sucesos = cur.fetchall()
    cur.close()
    return render_template('admin_validar_sucesos.html', sucesos=sucesos, usuario=session['nombre'])

@app.route('/seguimientos/crear/<int:id_suceso>', methods=['GET', 'POST'])
def crear_seguimiento(id_suceso):
    """
    Permite a los administradores crear seguimientos para sucesos específicos
    GET: Muestra formulario para crear seguimiento
    POST: Guarda el nuevo seguimiento en la base de datos
    
    Args:
        id_suceso (int): ID del suceso al que se le creará el seguimiento
    """
    # Solo administradores pueden crear seguimientos
    if 'id' not in session or session.get('rol') != 'Administrador':
        flash('Acceso restringido solo para administradores.', 'error')
        return redirect(url_for('principal'))

    if request.method == 'POST':
        # Obtener datos del formulario
        titulo = request.form['titulo']
        descripcion = request.form['descripcion']
        fecha_hora = request.form['fecha_hora']
        direccion = request.form['direccion']
        latitud = request.form.get('latitud')
        longitud = request.form.get('longitud')
        id_usuario = session['id']

        # Validar que la fecha del seguimiento sea futura
        ahora = datetime.now().strftime('%Y-%m-%dT%H:%M')
        if fecha_hora <= ahora:
            flash('La fecha y hora del seguimiento debe ser futura.', 'error')
            return render_template('crear_seguimiento.html', id_suceso=id_suceso)
        
        # Validar campos requeridos
        if not all([titulo, descripcion, fecha_hora, direccion, latitud, longitud]):
            flash('Por favor completa todos los campos y selecciona la ubicación en el mapa.', 'error')
            return render_template('crear_seguimiento.html', id_suceso=id_suceso)
        
        # Insertar el seguimiento en la base de datos
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO Seguimientos (Titulo, Descripcion, FechaHora, Direccion, IdUsuario, IdSuceso, Latitud, Longitud)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (titulo, descripcion, fecha_hora, direccion, id_usuario, id_suceso, latitud, longitud))
        mysql.connection.commit()
        cur.close()
        flash('Seguimiento creado correctamente.', 'success')
        return redirect(url_for('ver_seguimientos', id_suceso=id_suceso))

    return render_template('crear_seguimiento.html', id_suceso=id_suceso)

@app.route('/suceso/<int:id_suceso>/seguimientos')
def ver_seguimientos(id_suceso):
    """
    Muestra todos los seguimientos de un suceso específico
    
    Args:
        id_suceso (int): ID del suceso cuyos seguimientos se mostrarán
    """
    cur = mysql.connection.cursor()
    # Obtener información del suceso
    cur.execute("SELECT Titulo FROM Sucesos WHERE IdSuceso=%s", (id_suceso,))
    suceso = cur.fetchone()
    
    if not suceso:
        flash('Suceso no encontrado.', 'error')
        return redirect(url_for('listar_sucesos'))
    
    # Obtener todos los seguimientos del suceso
    cur.execute("""
        SELECT IdSeguimiento, Titulo, Descripcion, FechaHora, Direccion, Latitud, Longitud
        FROM Seguimientos
        WHERE IdSuceso=%s
        ORDER BY FechaHora DESC
    """, (id_suceso,))
    seguimientos = cur.fetchall()
    cur.close()
    
    return render_template('ver_seguimientos.html', 
                         seguimientos=seguimientos, 
                         suceso=suceso[0], 
                         id_suceso=id_suceso)

def reportes_ultimos_dias(cur, days=7):
    """
    Devuelve listas de fechas (YYYY-MM-DD) 
    y conteos de reportes para los últimos días, 
    rellenando con ceros los días sin reportes.
    """
    hoy = datetime.now().date()
    fechas = [(hoy - timedelta(days=i)).strftime('%Y-%m-%d') for i in reversed(range(days))]
    conteos = {fecha: 0 for fecha in fechas}
    cur.execute(f"""
        SELECT DATE_FORMAT(FechaHora, '%Y-%m-%d') as dia, COUNT(*) as cantidad
        FROM Sucesos 
        WHERE Estado='validado' 
        AND FechaHora >= DATE_SUB(NOW(), INTERVAL {days} DAY)
        GROUP BY DATE_FORMAT(FechaHora, '%Y-%m-%d')
        ORDER BY dia ASC
    """)
    rows = cur.fetchall() or []
    for row in rows:
        conteos[row[0]] = row[1]
    return fechas, [conteos[fecha] for fecha in fechas]

@app.route('/estadisticas')
def estadisticas():
    """
    Muestra un grafico de estadiscticas por categorias 
    y por actividad en los iltimo 7 y 30 dias.
    """
    if 'id' not in session:
        return redirect(url_for('login'))
    cur = mysql.connection.cursor()
    # Estadísticas generales
    cur.execute("SELECT COUNT(*) FROM Sucesos WHERE Estado='validado'")
    total_sucesos_validados = cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM Sucesos WHERE Estado='pendiente'")
    total_sucesos_pendientes = cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM Sucesos WHERE Estado='rechazado'")
    total_sucesos_rechazados = cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM Usuarios WHERE Estado='Activo'")
    total_usuarios_activos = cur.fetchone()[0] or 0
    # Estadísticas por categoría (para gráfico)
    cur.execute("""
        SELECT NombreCategoria, COUNT(*) as cantidad
        FROM Sucesos 
        WHERE Estado='validado'
        GROUP BY NombreCategoria
        ORDER BY cantidad DESC
    """)
    rows_categoria = cur.fetchall() or []
    categorias = [row[0] for row in rows_categoria]
    conteos = [row[1] for row in rows_categoria]
    # Actividad últimos 7 días
    labels_tiempo, conteos_tiempo = reportes_ultimos_dias(cur, days=7)
    cur.close()
    return render_template('estadisticas.html',
                         total_sucesos_validados=total_sucesos_validados,
                         total_sucesos_pendientes=total_sucesos_pendientes,
                         total_sucesos_rechazados=total_sucesos_rechazados,
                         total_usuarios_activos=total_usuarios_activos,
                         categorias=categorias,
                         conteos=conteos,
                         labels_tiempo=labels_tiempo,
                         conteos_tiempo=conteos_tiempo,
                         usuario=session['nombre'])

@app.route('/estadisticas_datos')
def estadisticas_datos():
    """
    Permite ver las estadisticas
    en los ultimos 30 dias.
    """
    if 'id' not in session:
        return jsonify({'error': 'No autorizado'}), 401
    periodo = request.args.get('periodo', '7dias')
    days = 7 if periodo == '7dias' else 30
    cur = mysql.connection.cursor()
    labels, conteos = reportes_ultimos_dias(cur, days=days)
    cur.close()
    return jsonify({
        'labels': labels,
        'conteos': conteos
    })

@app.route('/borrar_cuentas', methods=['GET', 'POST'])
def borrar_cuentas():
    """
    Panel para administradores para gestionar cuentas de usuarios
    GET: Muestra lista de usuarios con opciones de eliminación
    POST: Elimina usuarios seleccionados
    """
    # Solo el administrador principal puede gestionar cuentas
    if 'id' not in session or session.get('rol') != 'Administrador' or session['id'] != 1:
        flash('Acceso restringido.', 'error')
        return redirect(url_for('principal'))
    
    cur = mysql.connection.cursor()
    cur.execute("SELECT IdUsuario, Nombre, Apellido, Correo, Rol, Estado FROM Usuarios ORDER BY IdUsuario")
    usuarios = cur.fetchall()
    cur.close()
    
    return render_template('borrar_cuentas.html', usuarios=usuarios, usuario=session['nombre'])

@app.route('/perfil', methods=['GET', 'POST'])
def perfil():
    """
    Permite a los usuarios ver y editar su información de perfil
    GET: Muestra información actual del usuario
    POST: Actualiza la información del perfil
    """
    if 'id' not in session:
        return redirect(url_for('login'))
    
    cur = mysql.connection.cursor()
    
    if request.method == 'POST':
        # Obtener datos del formulario
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        correo = request.form['correo']
        clave_actual = request.form.get('clave_actual')
        nueva_clave = request.form.get('nueva_clave')
        
        # Validar campos requeridos
        if not all([nombre, apellido, correo]):
            flash('Por favor completa todos los campos obligatorios.', 'error')
            return redirect(url_for('perfil'))
        
        # Si se quiere cambiar la contraseña, validar la actual
        if nueva_clave:
            if not clave_actual:
                flash('Debes ingresar tu contraseña actual para cambiarla.', 'error')
                return redirect(url_for('perfil'))
            
            # Verificar contraseña actual
            cur.execute("SELECT Contraseña FROM Usuarios WHERE IdUsuario=%s", (session['id'],))
            hash_actual = cur.fetchone()[0]
            
            if not check_password_hash(hash_actual, clave_actual):
                flash('La contraseña actual es incorrecta.', 'error')
                return redirect(url_for('perfil'))
            
            # Actualizar con nueva contraseña
            nueva_hash = generate_password_hash(nueva_clave)
            cur.execute("""
                UPDATE Usuarios 
                SET Nombre=%s, Apellido=%s, Correo=%s, Contraseña=%s 
                WHERE IdUsuario=%s
            """, (nombre, apellido, correo, nueva_hash, session['id']))
        else:
            # Actualizar sin cambiar contraseña
            cur.execute("""
                UPDATE Usuarios 
                SET Nombre=%s, Apellido=%s, Correo=%s 
                WHERE IdUsuario=%s
            """, (nombre, apellido, correo, session['id']))
        
        mysql.connection.commit()
        session['nombre'] = nombre  # Actualizar nombre en sesión
        flash('Perfil actualizado correctamente.', 'success')
        return redirect(url_for('perfil'))
    
    # Obtener información actual del usuario (incluyendo ID para el template)
    cur.execute("SELECT IdUsuario, Nombre, Apellido, Correo, Rol FROM Usuarios WHERE IdUsuario=%s", (session['id'],))
    datos_usuario = cur.fetchone()
    cur.close()
    
    return render_template('perfil.html', 
                         datos_usuario=datos_usuario, 
                         usuario=session['nombre'])

@app.route('/eliminar_cuenta', methods=['POST'])
def eliminar_cuenta():
    """
    Permite a los usuarios eliminar su propia cuenta
    Solo disponible para usuarios normales (no administradores)
    """
    if 'id' not in session:
        return redirect(url_for('login'))
    
    # Los administradores no pueden eliminar su cuenta por seguridad
    if session.get('rol') == 'Administrador':
        flash('Los administradores no pueden eliminar su cuenta por seguridad.', 'error')
        return redirect(url_for('perfil'))
    
    # Obtener contraseña para confirmar eliminación
    clave = request.form.get('clave')
    if not clave:
        flash('Debes ingresar tu contraseña para confirmar la eliminación.', 'error')
        return redirect(url_for('perfil'))
    
    cur = mysql.connection.cursor()
    
    # Verificar contraseña
    cur.execute("SELECT Contraseña FROM Usuarios WHERE IdUsuario=%s", (session['id'],))
    hash_actual = cur.fetchone()[0]
    
    if not check_password_hash(hash_actual, clave):
        flash('La contraseña es incorrecta.', 'error')
        return redirect(url_for('perfil'))
    
    # Eliminar la cuenta (cambiar estado a 'Inactivo' en lugar de eliminar físicamente)
    cur.execute("UPDATE Usuarios SET Estado='Inactivo' WHERE IdUsuario=%s", (session['id'],))
    mysql.connection.commit()
    cur.close()
    
    # Cerrar sesión
    session.clear()
    flash('Tu cuenta ha sido eliminada correctamente.', 'success')
    return redirect(url_for('login'))

# PUNTO DE ENTRADA DE LA APLICACIÓN

if __name__ == '__main__':
    """
    Punto de entrada principal de la aplicación
    Inicia el servidor Flask en modo de desarrollo
    """
    app.run(debug=True, host='0.0.0.0', port=5000)
