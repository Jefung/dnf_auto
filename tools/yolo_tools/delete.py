import os


def delete_files_with_prefix(folder_path, prefix):
    cnt = 0
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.startswith(prefix):
                file_path = os.path.join(root, file)
                cnt += 1
                try:
                    os.remove(file_path)
                    print(f"已成功删除文件: {file_path}")
                except OSError as e:
                    print(f"删除文件 {file_path} 时出错: {e}")
    print("删除完成：\n 目录夹： {} \n 文件数: {}".format(folder_path, cnt))


if __name__ == "__main__":
    prefix = "背景_dhxbx_"
    folder = r'D:\yolo\datasets\adgd'
    folder_path1 = os.path.join(folder, 'images')
    folder_path2 = os.path.join(folder, 'labels')
    delete_files_with_prefix(folder_path1, prefix)
    delete_files_with_prefix(folder_path2, prefix)
