#!/usr/bin/env python3
"""
Script para hashear contraseñas existentes en la base de datos
Integrity Security - Sistema de Seguridad Ciudadana

Este script:
1. Se conecta a la base de datos MySQL
2. Lee todas las contraseñas en texto plano de la tabla Usuarios
3. Las hashea usando el mismo método que la aplicación principal
4. Actualiza la base de datos con las contraseñas hasheadas

IMPORTANTE: Ejecutar solo una vez para migrar contraseñas existentes
"""

import mysql.connector
from werkzeug.security import generate_password_hash
import sys
import getpass

# Configuración de la base de datos (ajustar según tu configuración)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'Integrity_Security'
}

def conectar_bd():
    """Establece conexión con la base de datos"""
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        print("Conexión a la base de datos establecida")
        return conexion
    except mysql.connector.Error as error:
        print(f"Error al conectar a la base de datos: {error}")
        sys.exit(1)

def verificar_contraseñas_hasheadas(cursor):
    """Verifica si ya existen contraseñas hasheadas en la base de datos"""
    cursor.execute("SELECT Contraseña FROM Usuarios LIMIT 1")
    resultado = cursor.fetchone()
    
    if resultado and resultado[0]:
        # Verifica si la contraseña ya está hasheada (empieza con 'pbkdf2:')
        return resultado[0].startswith('pbkdf2:')
    return False

def obtener_usuarios_sin_hash(cursor):
    """Obtiene todos los usuarios con contraseñas en texto plano"""
    cursor.execute("""
        SELECT IdUsuario, Nombre, Apellido, Correo, Contraseña 
        FROM Usuarios 
        WHERE Contraseña IS NOT NULL AND Contraseña != ''
    """)
    return cursor.fetchall()

def hashear_contraseñas():
    """Función principal para hashear todas las contraseñas"""
    print("Script de Hasheo de Contraseñas")
    print("=" * 50)
    
    # Solicitar confirmación del usuario
    print("\n ADVERTENCIA: Este script modificará todas las contraseñas en la base de datos.")
    print("   Solo ejecutar si las contraseñas están en texto plano y necesitan ser hasheadas.")
    
    confirmacion = input("\n¿Estás seguro de que quieres continuar? (sí/no): ").lower()
    if confirmacion not in ['sí', 'si', 's', 'yes', 'y']:
        print("Operación cancelada")
        return
    
    # Conectar a la base de datos
    conexion = conectar_bd()
    cursor = conexion.cursor()
    
    try:
        # Verificar si ya hay contraseñas hasheadas
        if verificar_contraseñas_hasheadas(cursor):
            print("\n ADVERTENCIA: Ya existen contraseñas hasheadas en la base de datos.")
            print("   Ejecutar este script nuevamente puede causar problemas.")
            
            confirmacion2 = input("¿Continuar de todas formas? (sí/no): ").lower()
            if confirmacion2 not in ['sí', 'si', 's', 'yes', 'y']:
                print("Operación cancelada")
                return
        
        # Obtener todos los usuarios
        usuarios = obtener_usuarios_sin_hash(cursor)
        
        if not usuarios:
            print("No se encontraron usuarios con contraseñas para hashear")
            return
        
        print(f"\n Se encontraron {len(usuarios)} usuarios para procesar")
        
        # Procesar cada usuario
        usuarios_procesados = 0
        errores = 0
        
        for usuario in usuarios:
            id_usuario, nombre, apellido, correo, contraseña_actual = usuario
            
            try:
                # Verificar si la contraseña ya está hasheada
                if contraseña_actual.startswith('pbkdf2:'):
                    print(f" Usuario {nombre} {apellido}: Contraseña ya hasheada, saltando...")
                    continue
                
                # Hashear la contraseña
                contraseña_hash = generate_password_hash(contraseña_actual)
                
                # Actualizar en la base de datos
                cursor.execute(
                    "UPDATE Usuarios SET Contraseña = %s WHERE IdUsuario = %s",
                    (contraseña_hash, id_usuario)
                )
                
                print(f"Usuario {nombre} {apellido} ({correo}): Contraseña hasheada correctamente")
                usuarios_procesados += 1
                
            except Exception as error:
                print(f"Error al procesar usuario {nombre} {apellido}: {error}")
                errores += 1
        
        # Confirmar cambios
        conexion.commit()
        
        print("\n" + "=" * 50)
        print("RESUMEN DEL PROCESO")
        print("=" * 50)
        print(f"Usuarios procesados exitosamente: {usuarios_procesados}")
        print(f"Errores encontrados: {errores}")
        print(f"Total de usuarios en la base de datos: {len(usuarios)}")
        
        if errores == 0:
            print("\n¡Todas las contraseñas han sido hasheadas correctamente!")
        else:
            print(f"\nSe encontraron {errores} errores. Revisar los logs anteriores.")
    
    except Exception as error:
        print(f"Error general: {error}")
        conexion.rollback()
    finally:
        cursor.close()
        conexion.close()
        print("\nConexión a la base de datos cerrada")

if __name__ == "__main__":
    # Verificar argumentos de línea de comandos
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        mostrar_ayuda()
    else:
        hashear_contraseñas() 