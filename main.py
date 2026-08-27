import sys
from cx_Freeze import setup, Executable

# Имя файла .exe
exe_name = "main_ai.exe"

# Имя скрипта Python
script_name = "main_ai.py"

# Список необходимых библиотек
includes = ['tkinter', 'shutil', 'roboflow', 'pillow', 'opencv-python', 'os', 'math']

# Создание файла log.txt
with open('log.txt', 'w') as f:
    pass

# Добавление файла log.txt в список файлов для упаковки
files = ['log.txt']

# Конфигурация для упаковки в .exe файл
options = {
    'build_exe': {
        'includes': includes,
        'include_files': files,
        'excludes': ['pytest', 'unittest']
    }
}

# Создание .exe файла
setup(
    name=exe_name,
    version='1.0',
    description='Dron detecting app',
    options=options,
    executables=[Executable(script_name)]
)