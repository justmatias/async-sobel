import imghdr
import json
import os
import time
import uuid

import cv2
import numpy as np
import pika
from flask import Flask, jsonify, request
from plugins.bucket.storage_client import upload_image
from plugins.rabbitmq.rabbit_client import rabbit_connect
from plugins.redis.redis_client import redis_connect
from utils.split import split_image

app = Flask(__name__)


redis_connection = redis_connect()
rabbitmq_channel = rabbit_connect()


def get_redis_connection():
    return redis_connection


def get_rabbitmq_channel():
    return rabbitmq_channel


@app.route("/api/status", methods=['GET'])
def status():
    return jsonify({"code": "200", "status": "OK", "description": "Split service is working..."})


@app.route("/api/split/<task_id>", methods=['POST'])
def split(task_id):
    if request.method == 'POST':
        num_fragments = os.environ.get('FRAGMENTS_COUNT')
        num_fragments = int(num_fragments)

        if num_fragments < 1 or num_fragments > 20:
            return jsonify({'Bad request': 'El número de fragmentos debe estar entre 1 y 16'}), 400

        try:
            if 'image' in request.files:
                image_file = request.files['image']
                image_data = image_file.read()
                image_type = imghdr.what(None, h=image_data)

                if image_type not in ['jpeg', 'png', 'bmp', 'jpg']:
                    return jsonify({'Bad request': 'Formato de imagen no válido. Solo se permiten archivos PNG, JPG o BMP.'}), 400

                nparr = np.frombuffer(image_data, np.uint8)

                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                if image is None:
                    return jsonify({'Internal server error': 'Ocurrió un error al procesar la imagen'}), 500

                fragments = split_image(image, num_fragments)

                subtasks = []

                rabbitmq_channel = get_rabbitmq_channel()
                for fragment in fragments:
                    upload_image(fragment)
                    subtask_id = str(uuid.uuid4())
                    subtask = {
                        "task_id": task_id,
                        "subtask_id": subtask_id,
                        "fragment_name": fragment,
                    }

                    properties = pika.BasicProperties(
                        delivery_mode=pika.spec.PERSISTENT_DELIVERY_MODE)

                    rabbitmq_channel.basic_publish(
                        exchange='sobel', routing_key='pre',
                        properties=properties,
                        body=json.dumps(subtask))

                    subtasks.append(subtask_id)

                r = get_redis_connection()

                r.hset(task_id, mapping={
                    "subtasks_count": len(subtasks),
                    "completed_subtasks": 0,
                    "status": "PENDING",
                    "fragments": json.dumps(fragments),
                    "created_at": int(time.time()),
                    "completed_at": 0,
                })

            return jsonify({'OK': 'Imagen fragmentada correctamente'}), 200
        except internal_server_error:
            return jsonify({'Internal server error': 'Ocurrio un error al dividir la imagen. Reintente en unos momentos.'}), 500

    else:
        return jsonify({'Method not allowed': 'Método no permitido'}), 405


@ app.errorhandler(500)
def internal_server_error(error):
    print("Se ha producido un error interno del servidor:", error)
