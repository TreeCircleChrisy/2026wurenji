from PIL import Image
import os
import tifffile

# 参数设置
input_path = "D:/刘天驰/750项目/20千米_大图/20千米_大图/L19/20千米.tif"  # 替换为你的大图路径
output_dir = "D:/刘天驰/750项目/20千米_大图/20千米_大图/tiles"                 # 输出文件夹
tile_size = 2048                     # 每个裁剪块大小（像素）

# 创建输出目录
os.makedirs(output_dir, exist_ok=True)

# 打开大图（使用 tifffile 兼容性更强）
with tifffile.TiffFile(input_path) as tif:
    img_array = tif.asarray()
    img = Image.fromarray(img_array)

width, height = img.size
print(f"原图尺寸: {width} x {height}")

# 裁剪成小图块
count = 0
for top in range(0, height, tile_size):
    for left in range(0, width, tile_size):
        box = (left, top, min(left + tile_size, width), min(top + tile_size, height))
        tile = img.crop(box)
        
        tile_filename = os.path.join(output_dir, f"tile_{top}_{left}.png")
        tile.save(tile_filename)
        count += 1

print(f"已保存 {count} 个 tile 到文件夹: {output_dir}")
