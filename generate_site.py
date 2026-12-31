import os
import glob
from datetime import datetime

# 配置
MODEL_DIR = "Model"
ROOT_INDEX = "index.html"
IMAGE_EXTENSIONS = ['*.jpg', '*.jpeg', '*.png', '*.gif', '*.webp']

def get_images(folder_path):
    """获取文件夹内所有图片文件，按文件名排序"""
    images = []
    for ext in IMAGE_EXTENSIONS:
        images.extend(glob.glob(os.path.join(folder_path, ext)))
    images.sort()
    return images

def generate_detail_html(model_name, image_filenames):
    """
    为单个模型子文件夹生成详情页 HTML
    注意：此 HTML 将保存在子文件夹内，所以图片引用直接使用文件名即可
    """
    if not image_filenames:
        return None
    
    img_tags = ""
    for img_name in image_filenames:
        img_tags += f'''
        <div class="img-item">
            <img src="{img_name}" alt="{model_name} - {img_name}" loading="lazy">
        </div>'''

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{model_name} - 详情</title>
    <style>
        body {{ font-family: sans-serif; background: #f4f4f4; margin: 0; padding: 20px; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }}
        h1 {{ margin: 0; color: #333; }}
        .back-btn {{ text-decoration: none; color: #007bff; font-weight: bold; }}
        .gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; }}
        .img-item {{ background: white; padding: 10px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
        img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>{model_name}</h1>
            <a href="../index.html" class="back-btn">&larr; 返回首页</a>
        </header>
        <div class="gallery">
            {img_tags}
        </div>
    </div>
</body>
</html>"""
    return html_content

def generate_root_index(models_info):
    """
    生成根目录 index.html
    models_info: list of dicts [{'name': str, 'link': str, 'cover': str}]
    """
    cards_html = ""
    
    if not models_info:
        cards_html = "<p>暂无模型数据，请在 Model 文件夹下添加包含图片的子文件夹。</p>"
    else:
        for model in models_info:
            # 如果找不到封面图，使用占位符或默认图，这里假设一定有图片因为前面过滤了
            cover_src = model['cover']
            link_href = model['link']
            name = model['name']
            
            cards_html += f"""
            <div class="card">
                <a href="{link_href}">
                    <div class="card-image">
                        <img src="{cover_src}" alt="{name}">
                    </div>
                    <div class="card-title">{name}</div>
                </a>
            </div>
            """

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>模型画廊首页</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f9f9f9; margin: 0; padding: 0; }}
        header {{ background: #fff; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); text-align: center; }}
        h1 {{ margin: 0; color: #2c3e50; }}
        .container {{ max-width: 1200px; margin: 30px auto; padding: 0 20px; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 25px; }}
        .card {{ background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.08); transition: transform 0.2s, box-shadow 0.2s; }}
        .card:hover {{ transform: translateY(-5px); box-shadow: 0 8px 16px rgba(0,0,0,0.12); }}
        .card a {{ text-decoration: none; color: inherit; display: block; }}
        .card-image {{ height: 180px; overflow: hidden; background: #eee; }}
        .card-image img {{ width: 100%; height: 100%; object-fit: cover; transition: transform 0.3s; }}
        .card:hover .card-image img {{ transform: scale(1.05); }}
        .card-title {{ padding: 15px; font-size: 1.1em; font-weight: 600; text-align: center; color: #333; }}
        footer {{ text-align: center; padding: 40px; color: #888; font-size: 0.9em; }}
    </style>
</head>
<body>
    <header>
        <h1>模型展示画廊</h1>
    </header>
    <div class="container">
        <div class="grid">
            {cards_html}
        </div>
    </div>
    <footer>
        <p>最后更新: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    </footer>
</body>
</html>"""
    return html_content

def main():
    if not os.path.exists(MODEL_DIR):
        print(f"错误: 未找到 '{MODEL_DIR}' 文件夹")
        return

    models_info = []

    # 1. 遍历 Model 目录下的所有子文件夹
    for item in sorted(os.listdir(MODEL_DIR)):
        item_path = os.path.join(MODEL_DIR, item)
        
        # 确保是目录且不是隐藏文件夹
        if os.path.isdir(item_path) and not item.startswith('.'):
            images = get_images(item_path)
            
            if images:
                # 获取图片文件名列表（用于详情页HTML引用）
                image_filenames = [os.path.basename(img) for img in images]
                
                # --- 动作 A: 生成子文件夹内的详情页 index.html ---
                detail_html = generate_detail_html(item, image_filenames)
                detail_path = os.path.join(item_path, "index.html")
                with open(detail_path, 'w', encoding='utf-8') as f:
                    f.write(detail_html)
                print(f"已生成详情页: {detail_path}")
                
                # --- 动作 B: 收集信息用于生成主页 ---
                # 主页链接指向: Model/子文件夹名/index.html
                link_path = f"{item}/index.html"
                # 封面图路径: Model/子文件夹名/第一张图片.jpg
                cover_path = f"{item}/{image_filenames[0]}"
                
                models_info.append({
                    'name': item,
                    'link': link_path,
                    'cover': cover_path
                })

    # 2. 生成根目录 index.html
    root_html = generate_root_index(models_info)
    with open(ROOT_INDEX, 'w', encoding='utf-8') as f:
        f.write(root_html)
    print(f"已生成主页索引: {ROOT_INDEX}")
    print(f"共处理 {len(models_info)} 个模型项目")

if __name__ == "__main__":
    main()
