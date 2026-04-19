from flask import request, jsonify
from db import execute
from errors import ERRORS


def crear_usuario():
    # TODO: Leer body (nombre, email). No requiere auth 
    data = request.get_json()
    
    #Obtener los campos
    nombre = data.get("nombre")
    email = data.get("email")
    if not nombre or not email:
        return ERRORS["MISSING_REQUIRED_FIELDS"]("Nombre y email son requeridos")

    query = f"SELECT * FROM usuarios WHERE email = '{email}'"
    response = execute(query)

    if response == False: return ERRORS["UNKNOWN_ERROR"]("Error al obtener usuarios")

    if len(response) != 0: return ERRORS["CONFLICT"]("Email ya registrado")

    query = f"INSERT INTO usuarios (nombre, email) VALUES ('{nombre}', '{email}')"
    response = execute(query)
    if response == False: return ERRORS["UNKNOWN_ERROR"]("Error al crear usuario")
    
    return "", 201
    
def listar_usuarios():
    # TODO: Soportar paginación (limit, offset)
    limit = request.args.get('_limit', default=10, type=int)
    offset = request.args.get('_offset', default=0, type=int)

    # 2. La Query para traer los usuarios de tu tabla SQL
    query = f"SELECT id, nombre FROM usuarios LIMIT {limit} OFFSET {offset}"

    resultados = execute(query)

    if resultados is False:
        return ERRORS["DB_ERROR"], 500

    response = {
        "usuarios": resultados if resultados else [],
        "_links": {
            "_first": {"href": f"/usuarios?_offset=0&_limit={limit}"},
            "_prev": {"href": f"/usuarios?_offset={max(0, offset - limit)}&_limit={limit}"},
            "_next": {"href": f"/usuarios?_offset={offset + limit}&_limit={limit}"},
            "_last": {"href": f"/usuarios?_offset=100&_limit={limit}"}  # El offset del último es un cálculo estimado
        }
    }
    return jsonify(response), 200

def obtener_usuario(id):
    # TODO: Buscar usuario por ID
    #  Buscamos al usuario por su ID único
    query = f"SELECT id, nombre, email FROM usuarios WHERE id = {id}"

    res = execute(query)

    if res is False:
        return ERRORS["DB_ERROR"], 500

    if not res or len(res) == 0:
        return ERRORES["USUARIO_NOT_FOUND"], 404

    return jsonify(res), 200

def reemplazar_usuario(id):

    body = request.get_json()

    nombre = body.get("nombre")
    email = body.get("email")

    if not nombre or not email:
        return ERRORS["MISSING_REQUIRED_FIELDS"]("Nombre y email son requeridos")

    query = f"SELECT * FROM usuarios WHERE id = {id}"
    response = execute(query)

    if response == False:
        return ERRORS["UNKNOWN_ERROR"]("Error al obtener usuarios")

    if len(response) == 0:
        return ERRORS["NOT_FOUND"](f"Usuario con ID {id} no encontrado")

    query = f"SELECT * FROM usuarios WHERE email = '{email}' AND id != {id}"
    response = execute(query)

    if response == False:
        return ERRORS["UNKNOWN_ERROR"]("Error al verificar email")

    if len(response) != 0:
        return ERRORS["CONFLICT"]("Email ya registrado en otro usuario")

    query = f"UPDATE usuarios SET nombre = '{nombre}', email = '{email}' WHERE id = {id}"
    response = execute(query)

    if response == False:
        return ERRORS["UNKNOWN_ERROR"]("Error al actualizar usuario")

    return "", 204

def eliminar_usuario(id):
    # TODO: Eliminar usuario por ID
    #  Verificamos si el usuario existe antes de borrar
    query_busqueda = f"SELECT id FROM usuarios WHERE id = {id}"
    existe = execute(query_busqueda)

    if not existe:
        return ERRORS["USUARIO_NOT_FOUND"], 404

    query_borrar = f"DELETE FROM usuarios WHERE id = {id}"
    resultado = execute(query_borrar)

    return '', 204
