from PIL import Image
import os

def slice_image(image_path, slice_width, slice_height, step):
    try:
        # 打开图片
        image = Image.open(image_path)
        width, height = image.size
        x, y = 0, 0
        slice_count = 0

        while y + slice_height <= height:
            # 向右移动
            while x + slice_width <= width:
                # 裁剪图片
                box = (x, y, x + slice_width, y + slice_height)
                slice_img = image.crop(box)
                # 保存裁剪后的图片
                os.makedirs(folder_path + image_name, exist_ok=True)
                slice_img.save(folder_path + image_name + f'/slice_{slice_count:04d}.png')  # 使用四位序号
                slice_count += 1
                x += step

            # 向下移动
            y += slice_height
            if y + slice_height <= height:
                # 向左移动
                x = width - slice_width
                while x >= 0:
                    box = (x, y, x + slice_width, y + slice_height)
                    slice_img = image.crop(box)
                    os.makedirs(folder_path + image_name, exist_ok=True)
                    slice_img.save(folder_path + image_name + f'/slice_{slice_count:04d}.png')  # 使用四位序号
                    slice_count += 1
                    x -= step
                # 再向下移动
                y += slice_height
                x = 0

    except FileNotFoundError:
        print("错误: 未找到指定的图片文件。")
    except Exception as e:
        print(f"错误: 发生了未知错误: {e}")


if __name__ == "__main__":
    folder_path = 'D:/刘天驰/750项目/dataset/dota/test/'  # 请替换为实际的图片文件夹路径
    image_name = 'P0000'
    image_path = folder_path + image_name + '.png'  # 请替换为实际的图片路径
    print(image_path)
    slice_width = 640  # 小图的宽度
    slice_height = 640  # 小图的高度
    step = 10  # 滑框每次移动的像素值
    slice_image(image_path, slice_width, slice_height, step)