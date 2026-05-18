import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json

# 1. Đọc dữ liệu vào Pandas DataFrame
data = []
with open('data.json', 'r', encoding='utf-8') as f:
    for line in f:
        data.extend(json.loads(line))

df = pd.DataFrame(data)

# 2. Làm sạch và gom cụm dữ liệu (chia lưới 100x100)
df['grid_x'] = (df['x'] // 100) * 100
df['grid_y'] = (df['y'] // 100) * 100

# 3. Tạo ma trận phân bổ tần suất
heatmap_data = df.groupby(['grid_y', 'grid_x']).size().unstack(fill_value=0)

# 4. Trực quan hóa bằng Seaborn
plt.figure(figsize=(12, 8))
sns.heatmap(heatmap_data, cmap="YlOrRd", annot=False, cbar_kws={'label': 'Mức độ tương tác'})
plt.title("Biểu đồ nhiệt phân tích hành vi chuột của người dùng", fontsize=16)
plt.xlabel("Trục X (Pixel)", fontsize=12)
plt.ylabel("Trục Y (Pixel)", fontsize=12)

# Lưu ảnh để chèn vào báo cáo
plt.savefig('heatmap_report.png', dpi=300, bbox_inches='tight')
print("✅ Đã xuất biểu đồ thành heatmap_report.png")