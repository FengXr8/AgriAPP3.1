import os

# 原始路径使用原始字符串，避免转义问题
root = r"D:\病虫害项目\pest-disease-ai\dataset_processing\split_data\train"
total_img = 0

# 先判断顶层文件夹是否存在
if not os.path.exists(root):
    print(f"错误：路径不存在 -> {root}")
else:
    cls_list = os.listdir(root)
    print(f"检测到train下总文件夹数量：{len(cls_list)}")
    for cls_name in cls_list:
        cls_full_path = os.path.join(root, cls_name)
        if os.path.isdir(cls_full_path):
            # 筛选图片格式
            img_files = []
            for f in os.listdir(cls_full_path):
                lower_name = f.lower()
                if lower_name.endswith((".jpg", ".png", ".jpeg")):
                    img_files.append(f)
            print(f"类别【{cls_name}】：{len(img_files)} 张图片")
            total_img += len(img_files)
    print(f"\n===== train 数据集总图片：{total_img} 张 =====")