from flask import Flask, request, jsonify
from flask_cors import CORS
import pika
import json

app = Flask(__name__)
CORS(app) 

AMQP_URL = 'amqps://oywkcidc:HBhAlDcRM641CCP3XPXPBtZwLTpHbfDS@beetle.lmq.cloudamqp.com/oywkcidc'

@app.route('/track', methods=['POST'])
def track():
    data = request.json
    
    try:
        # Mở kết nối lên CloudAMQP
        params = pika.URLParameters(AMQP_URL)
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        
        # Khai báo hàng đợi (queue)
        channel.queue_declare(queue='mouse_events')
        
        # Đẩy dữ liệu vào queue
        channel.basic_publish(
            exchange='',
            routing_key='mouse_events',
            body=json.dumps(data)
        )
        
        # Đóng kết nối sau khi đẩy xong
        connection.close()
        
        print(f"🚀 [API] Đã đẩy {len(data)} tọa độ lên Cloud RabbitMQ.")
        return jsonify({"status": "ok"})
        
    except Exception as e:
        print(f"❌ Lỗi kết nối Message Queue: {e}")
        return jsonify({"status": "error"}), 500

@app.route('/')
def home():
    return "API Gateway & Cloud Message Queue OK"

if __name__ == '__main__':
    app.run(debug=True, port=5000)