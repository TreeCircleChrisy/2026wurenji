from PIL import Image
Image.MAX_IMAGE_PIXELS = None
# 读取原图
img = Image.open("D:/刘天驰/750项目/代码/algo_soft/images/20千米.jpg")  # 替换为你的文件名

# 目标尺寸
max_size = (10000, 10000)

# 缩放图像，保持纵横比
img_resized = img.resize(max_size, Image.LANCZOS)  # 强制缩放到10000x10000，可能会拉伸

# ✅ 如果你想“等比例缩放”但最长边不超过10000，用 thumbnail 更合适：
# img.thumbnail(max_size, Image.LANCZOS)

# 保存新图像
img_resized.save("compressed_image.png", dpi=(300, 300))
