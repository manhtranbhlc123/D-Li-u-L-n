import pika
import json
import time
from hdfs import InsecureClient

# ================= CẤU HÌNH HDFS =================
# Kết nối đến NameNode (Mặc định cổng 9870). 
# Đảm bảo 'user' khớp với user Hadoop trên máy bạn (thường là hadoop hoặc tên máy tính).
hdfs_client = InsecureClient('http://localhost:9870', user='hadoop')
HDFS_DIR = '/user/hadoop/mouse_data/'

# ================= CẤU HÌNH CLOUDAMQP =================
AMQP_URL = 'amqps://oywkcidc:HBhAlDcRM641CCP3XPXPBtZwLTpHbfDS@beetle.lmq.cloudamqp.com/oywkcidc'
BATCH_SIZE = 50  # Để test nhanh, đang set là 50. Khi báo cáo chính thức hãy đổi thành 500
batch_data = []

def save_batch_data(data_batch):
    """Ghi dữ liệu theo lô (Batching) thẳng xuống cụm HDFS"""
    timestamp = int(time.time() * 1000)
    filename = f"batch_{timestamp}.json"
    filepath = HDFS_DIR + filename
    
    # Chuyển mảng dữ liệu thành chuỗi JSON
    json_content = json.dumps(data_batch)
    
    try:
        # Ghi trực tiếp lên HDFS (Ghi vào DataNode)
        hdfs_client.write(filepath, data=json_content, encoding='utf-8')
        print(f"📁 [HDFS] Đã lưu block dữ liệu thành công tại: {filepath}")
    except Exception as e:
        print(f"❌ Lỗi ghi HDFS: {e}")
        print("💡 Gợi ý: Kiểm tra xem Hadoop đã chạy chưa và thư mục HDFS đã được tạo chưa?")

def callback(ch, method, properties, body):
    global batch_data
    events = json.loads(body)
    batch_data.extend(events)
    
    if len(batch_data) >= BATCH_SIZE:
        print(f"📦 Đạt ngưỡng {len(batch_data)} bản ghi. Đang đẩy xuống HDFS...")
        save_batch_data(batch_data)
        batch_data.clear()

# Kết nối lên Message Queue
params = pika.URLParameters(AMQP_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()
channel.queue_declare(queue='mouse_events')

print('⏳ Worker (HDFS Ingestion) đang chạy. Chờ dữ liệu từ CloudAMQP...')
channel.basic_consume(queue='mouse_events', on_message_callback=callback, auto_ack=True)

try:
    channel.start_consuming()
except KeyboardInterrupt:
    print("Dừng Worker.")