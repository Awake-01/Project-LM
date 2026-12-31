import os
import glob
from datetime import datetime

# 配置
MODEL_DIR = "Model"
OUTPUT_INDEX = "index.html"
IMAGE_EXTENSIONS = ['*.jpg', '*.jpeg', '*.png', '*.gif', '*.webp']

def get_images(folder_path):
    """获取文件夹内所有图片文件"""
    images = []
    for ext in IMAGE_EXTENSIONS:
        images.extend(glob.glob(os.path.join(folder_path, ext)))
    # 排序，确保顺序一致
    images.sort()
    return images

def generate_model_html(model_name, image_paths, relative_path_prefix):
    """为单个模型生成HTML内容"""
    # 如果没有图片，跳过
    if not image_paths:
        return None
    
    # 生成图片标签
    img_tags = ""
    for img in image_paths:
        # 获取相对路径，用于HTML引用
        rel_img_path = os.path.relpath(img, start=os.path.dirname(model_name)) 
        # 注意：如果html生成在子文件夹内，路径逻辑不同。
        # 这里我们假设每个子文件夹生成一个 index.html
        img_filename = os.path.basename(img)
        img_tags += f'<div class="image-container"><img src="{img_filename}" alt="{model_name}" loading="lazy"></div>\n'

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{model_name} - Model Gallery</title>
    <style>
        body {{ font-family: sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f4f4f4; }}
        h1 {{ text-align: center; color: #333; }}
        .gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }}
        .image-container {{ background: white; padding: 10px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
        img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}
        .back-link {{ display: inline-block; margin-bottom: 20px; text-decoration: none; color: #007bff; }}
    </style>
</head>
<body>
    <a href="../index.html" class="back-link">&larr; 返回首页</a>
    <h1>{model_name}</h1>
    <div class="gallery">
        {img_tags}
    </div>
</body>
</html>"""
    return html_content

def generate_index_html(models_data):
    """生成首页索引 HTML"""
    cards = ""
    for model_name, preview_img, link in models_data:
        cards += f"""
        <div class="card">
            <a href="{link}">
                <img src="{preview_img}" alt="{model_name}">
                <h3>{model_name}</h3>
            </a>
        </div>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Model Gallery</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f9f9f9; }}
        header {{ text-align: center; margin-bottom: 40px; }}
        h1 {{ color: #2c3e50; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; }}
        .card {{ background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); transition: transform 0.2s; }}
        .card:hover {{ transform: translateY(-5px); }}
        .card a {{ text-decoration: none; color: inherit; display: block; }}
        .card img {{ width: 100%; height: 200px; object-fit: cover; }}
        .card h3 {{ padding: 15px; margin: 0; font-size: 1.1em; text-align: center; }}
    </style>
</head>
<body>
    <header>
        <h1>Model Gallery</h1>
        <p>自动生成的模型展示页面</p>
    </header>
    <div class="grid">
        {cards}
    </div>
    <footer style="text-align:center; margin-top:50px; color:#888;">
        <p>Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    </footer>
</body>
</html>"""
    return html_content

def main():
    if not os.path.exists(MODEL_DIR):
        print(f"Error: Directory '{MODEL_DIR}' not found.")
        return

    models_data = [] # 存储 (name, preview_image_path_for_index, link_path)

    # 遍历 Model 下的子文件夹
    for item in sorted(os.listdir(MODEL_DIR)):
        item_path = os.path.join(MODEL_DIR, item)
        if os.path.isdir(item_path):
            images = get_images(item_path)
            if images:
                # 1. 生成子文件夹内的 index.html
                # 为了让图片路径简单，我们在子文件夹内生成 index.html
                # 图片引用直接使用文件名，因为 html 和图片在同一目录
                html_content = generate_model_html(item, images, item_path)
                
                sub_index_path = os.path.join(item_path, "index.html")
                with open(sub_index_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print(f"Generated: {sub_index_path}")

                # 2. 收集数据用于生成主页
                # 主页引用的图片路径需要相对于主页的位置
                # 假设主页在根目录，图片在 Model/item/xxx.jpg
                preview_img = images[0] 
                # 转换为 Web 相对路径: Model/item/image.jpg
                web_preview_path = os.path.relpath(preview_img, start=".")
                link_path = os.path.join(item, "index.html")
                
                models_data.append((item, web_preview_path, link_path))

    # 3. 生成根目录 index.html
    if models_data:
        index_html = generate_index_html(models_data)
        with open(OUTPUT_INDEX, 'w', encoding='utf-8') as f:
            f.write(index_html)
        print(f"Generated: {OUTPUT_INDEX}")
    else:
        print("No models with images found.")

if __name__ == "__main__":
    main()
