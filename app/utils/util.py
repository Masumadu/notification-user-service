import os


def create_directory(path: str, dir_name: str):
    dir_path = os.path.join(path, dir_name)
    return dir_path if os.path.exists(dir_path) else os.makedirs(dir_path)


def file_exist(path: str, file_name: str):
    file_path = os.path.join(path, file_name)
    return file_name if os.path.exists(file_path) else None
