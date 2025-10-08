import imghdr
import os
import uuid

import requests
from flask import Flask, jsonify, request
from storage_client import check_result

app = Flask(__name__)


@app.route("/api/status", methods=['GET'])
def status():
    return jsonify({"code": "200", "status": "OK", "description": "Entry server is working!"})


@app.route("/api/result/<task_id>", methods=['GET'])
# Client fetchs this endpoint to know if the sobel result is ready
def get_result(task_id):
    if request.method == 'GET':
        # TODO: Buscar en el bucket si está la imagen resultado.
        url = check_result(task_id)
        if (url):
            return jsonify({'COMPLETED': f"El resultado sobel de la imagen {task_id} ya está disponible", 'URL': url}), 200
        else:
            return jsonify({'PENDING': f"El resultado sobel de la imagen {task_id} aún no está disponible. Vuelva en unos momentos"}), 200
    else:
        return jsonify({'Method not allowed': 'Método no permitido'}), 405


@app.route("/api/result/<task_id>", methods=['POST'])
# This endpoint is called by the merger to store the final sobel result
def store_result(task_id):
    if request.method == 'POST':
        image_file = request.files['image']
        image_data = image_file.read()
        file_name = f"{task_id}.png"

        os.makedirs("results", exist_ok=True)

        with open(os.path.join("results", file_name), 'wb') as f:
            f.write(image_data)
        return jsonify({'OK': f"Resultado sobel de la imagen {task_id} almacenado correctamente"}), 200
    else:
        return jsonify({'Method not allowed': 'Método no permitido'}), 405


@app.route("/api/sobel", methods=['POST'])
# This endpoint is called by the client to start the sobel process
def sobel():
    if request.method == 'POST':
        try:
            if 'image' in request.files:
                image_file = request.files['image']
                image_data = image_file.read()
                image_type = imghdr.what(None, h=image_data)

                if image_type not in ['jpeg', 'png', 'bmp', 'jpg']:
                    return jsonify({'Bad request': 'Formato de imagen no válido. Solo se permiten archivos PNG, JPG o BMP.'}), 400

                task_id = str(uuid.uuid4())

                url = os.environ.get('SPLIT_SERVICE_URL')
                url = f"{url}/{task_id}"

                response = requests.post(
                    url, files={"image": image_data})

                if response.status_code == 200:
                    return jsonify({'OK': "Proceso sobel iniciado", 'TASK_ID': task_id}), 200
                else:
                    return jsonify({'Internal server error': 'Ocurrió un error al procesar la imagen. Reintente en unos momentos.'}), 500
        except internal_server_error as e:
            print(e)
            return jsonify({'Internal server error': 'Ocurrió un error al procesar la imagen. Reintente en unos momentos.'}), 500
    else:
        return jsonify({'Method not allowed': 'Método no permitido'}), 405


@app.errorhandler(500)
def internal_server_error(error):
    print("Se ha producido un error interno del servidor:", error)
