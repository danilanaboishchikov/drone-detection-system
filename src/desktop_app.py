# This code uses roboflow api, cv2 and tkinter for the target of looking for drons of videos and photos
# Этот код использует robotflow api, cv2 и tkinter для поиска фрагментов видео и фотографий
# Also you could fing version of this code for the Telegram bot API for more comfortable using and testing, but you can not send big files there
# Также вы могли бы найти версию этого кода для Telegram bot API для более удобного использования и тестирования, но вы не можете отправлять туда большие файлы

def print_error(text, type):
    print(text)


# import libs | Импорт библиотек
import tkinter as tk
from tkinter import filedialog, messagebox
import shutil
from roboflow import Roboflow
from PIL import Image, ImageDraw, ImageFont
import cv2
import os
import math
from pathlib import Path
from config import BASE_DIR, ROBOFLOW_API_KEY
os.chdir(BASE_DIR)

# declaring variables | объявление переменных
roboflow_api = ROBOFLOW_API_KEY
cut_frames, size_k = 5, 2
length, src = 0, ''
dir = []
dir2 = []
px1, px2, py1, py2 = 0, 0, 0, 0
cadrs_id, height, width = 0, 0, 0

# declaring of the roboflow api object | объявление объекта roboflow api
model = None
try:
    if not roboflow_api:
        raise RuntimeError('Set ROBOFLOW_API_KEY in .env before running detection.')
    rf = Roboflow(api_key=roboflow_api)
    project = rf.workspace().project("drons-detection_ss-r5mpa")
    model = project.version(3).model
except:
    print_error('Can not make connection with Roboflow', 'error')

def get_file_processing(cards, k):
    time = math.ceil(int(cards) // int(k) * 1.3)
    h = time // 3600
    m = (time % 3600) // 60
    s = (time % 3600) % 60
    time_text = ''
    if h > 0:
        time_text += str(h) + ' часов, '
    elif m > 0:
        time_text += str(m) + ' минут, '
    elif s > 0:
        time_text += str(s) + ' секунд, '

    if len(str(h)) < 2:
        h = str(h)
        h = '0' + h

    if len(str(s)) < 2:
        s = str(s)
        s = '0' + s

    if len(str(m)) < 2:
        m = str(m)
        m = '0' + m

    mess = f'{h}:{m}:{s}'
    return mess

# function for processing cadrs of video, it uses roboflow api ai model to make predictions on users cadrs
# функция для обработки кадров видел, использующая модель искусственного интеллекта через roboflow api чтобы делать предсказания на кадры пользователя
def cadrs_processing(photo_path):
    # making prediction for proto on photo_path, confidence is percentage of the minimum coefficient for assigning an object to a class
    # составление предсказания для фото с путём photo_path, confidence это минимальный процент коэффициента для предписания объекта классу
    global color,x1,y1,x2,y2, px1, px2, py1, py2, cadrs_id, dir, dir2
    if model is None:
        raise RuntimeError('Roboflow model is not initialized. Check ROBOFLOW_API_KEY in .env.')
    prediction = model.predict(photo_path, confidence=55, overlap=70).json()


    # declaring the image object and drawign object to visualize prediction
    # объявление объекта фотографии и объекта рисования для визуализации предсказания

    image = Image.open(photo_path)
    draw = ImageDraw.Draw(image)


    # checking if there are more than 1 object on the photo
    # проверка на наличия более, чем одного найденного объекта на фото
    if len(prediction['predictions']) > 1:
        prediction = model.predict(photo_path, confidence=55, overlap=60).json()

        for i in range(0, len(prediction['predictions'])):
            # getting data from the prediction json file
            # получение данных из файла json с предсказанием

            x = prediction['predictions'][i]['x']
            y = prediction['predictions'][i]['y']
            width = prediction['predictions'][i]['width']
            height = prediction['predictions'][i]['height']
            class_id = prediction['predictions'][i]['class']
            confidence = prediction['predictions'][i]['confidence']

            center, size = [x, y], [width, height]

            print(center, size, class_id, confidence)

            # count the position of the object
            # вычисляем координаты прямоугольника
            x1 = float(center[0] - (size[0] // 2) - 5)
            y1 = float(center[1] - (size[1] // 2) - 5)
            x2 = float(center[0] + (size[0] // 2) + 5)
            y2 = float(center[1] + (size[1] // 2) + 5)
            print(x1, y1)
            print(x2, y2)

            # choose the color of an object
            # выбор цвета объекта
            if class_id == 'bird':
                color = 'blue'
            elif class_id == 'dron':
                color = 'red'

            # declaring the image object and drawign object to visualize prediction
            # объявление объекта фотографии и объекта рисования для визуализации предсказания
            image = Image.open(photo_path)
            draw = ImageDraw.Draw(image)
            # drawing the rectangle and the class text and confidence
            # рисовать прямоугольник и написать текст и число
            draw.rectangle([x1, y1, x2, y2], outline=color)
            font = ImageFont.truetype("arial.ttf", 9)
            draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)
            return image
    else: # make the same but for 1 object | тоже самое, но для единичного объекта на фото
        x = prediction['predictions'][0]['x']
        y = prediction['predictions'][0]['y']
        width = prediction['predictions'][0]['width']
        height = prediction['predictions'][0]['height']
        class_id = prediction['predictions'][0]['class']
        confidence = prediction['predictions'][0]['confidence']

        center, size = [x, y], [width, height]

        print(center, size, class_id, confidence)

        x1 = center[0] - (size[0] // 2) - 5
        y1 = center[1] - (size[1] // 2) - 5
        x2 = center[0] + (size[0] // 2) + 5
        y2 = center[1] + (size[1] // 2) + 5
        print(x1, y1)
        print(x2, y2)
        print('--------')
        print(px1, py1)
        print(px2, py2)

        p_center = ((px1 + px2) / 2, (py1 + py2) / 2)
        c_center = ((x1 + x2) / 2, (y1 + y2) / 2)

        if c_center[0] > p_center[0]:
            dir.append('right')
        if c_center[0] < p_center[0]:
            dir.append('left')
        if c_center[1] > p_center[1]:
            dir2.append('down')
        if c_center[1] < p_center[1]:
            dir2.append('up')

        cadrs_id += 1

        if class_id == 'bird':
            color = 'blue'
        elif class_id == 'dron':
            color = 'red'

        draw.rectangle([x1, y1, x2, y2], outline=color)
        font = ImageFont.truetype("arial.ttf", 9)
        draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)

        px1, px2, py1, py2 = x1, x2, y1, y2

        return image

# func for 1 photo quick processing | функция обработки одного фото
def photo_processing(photo_path):
    global color
    prediction = model.predict(photo_path, confidence=51, overlap=65).json()

    time = get_file_processing(1, 1)
    messagebox.showinfo('Фото в процессе обработки...', f'Фото в процессе обработки... Подождите {time}.`')
    image = Image.open(photo_path)
    draw = ImageDraw.Draw(image)
    # checking if there are more than 1 object on the photo and all the same except saving and showing
    # проверка на наличия более, чем одного найденного объекта на фото
    if len(prediction['predictions']) > 1:
        for i in range(0, len(prediction['predictions'])):
            x = prediction['predictions'][i]['x']
            y = prediction['predictions'][i]['y']
            width = prediction['predictions'][i]['width']
            height = prediction['predictions'][i]['height']
            class_id = prediction['predictions'][i]['class']
            confidence = prediction['predictions'][i]['confidence']

            center, size = [x, y], [width, height]

            print(center, size, class_id, confidence)

            x1 = center[0] - (size[0] // 2) - 5
            y1 = center[1] - (size[1] // 2) - 5
            x2 = center[0] + (size[0] // 2) + 5
            y2 = center[1] + (size[1] // 2) + 5
            print(x1, y1)
            print(x2, y2)

            if class_id == 'bird':
                color = 'blue'
            elif class_id == 'dron':
                color = 'red'

            draw.rectangle([x1, y1, x2, y2], outline=color)
            font = ImageFont.truetype("arial.ttf", 9)
            draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)
            #image.show()

    else:
        x = prediction['predictions'][0]['x']
        y = prediction['predictions'][0]['y']
        width = prediction['predictions'][0]['width']
        height = prediction['predictions'][0]['height']
        class_id = prediction['predictions'][0]['class']
        confidence = prediction['predictions'][0]['confidence']

        center, size = [x, y], [width, height]

        print(center, size, class_id, confidence)

        x1 = center[0] - (size[0] // 2) - 5
        y1 = center[1] - (size[1] // 2) - 5
        x2 = center[0] + (size[0] // 2) + 5
        y2 = center[1] + (size[1] // 2) + 5
        print(x1, y1)
        print(x2, y2)

        if class_id == 'bird':
            color = 'blue'
        elif class_id == 'dron':
            color = 'red'


        draw.rectangle([x1, y1, x2, y2], outline=color)
        font = ImageFont.truetype("arial.ttf", 10)

        draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)
        #image.show()

    # saving the photo
    image.show()
    image.save('processed_photo.jpg', 'JPEG', quality=100)
    messagebox.showinfo('Фото сохранено!', 'Фото сохранено, как `processed_photo.jpg`')

def video_processing(video):
    global dir, dir2, cadrs_id, height, width
    messagebox.showinfo('Информация', 'Первоё введённое далее число - шаг взятия кадров, то есть если вы ввели 5, то из видео будет взят каждый 5-ый кадр.\n\nДалее идёт коэффициент сжатия фотографии. При вводе 1.5, разрешение всех кадров уменьшится в полтора раза.')
    # display a dialog box to get the framerate cutting and size cutting
    # отобразите диалоговое окно для настройки частоты кадров и разрешения видео
    root = tk.Tk()
    root.withdraw()
    x = tk.simpledialog.askinteger('Framerate Cutting', 'It means that the program will take every x-th frame')
    k = tk.simpledialog.askfloat('Size Cutting',
                                       'It means that the program reduces the resolution of each frame by k times')

    # create a directory to store the frames
    # # создайте каталог для хранения фреймов
    if not os.path.exists('frames'):
        os.makedirs('frames')

    # split the video into frames and resize every x-th frame by k
    # разделите видео на кадры и измените размер каждого x-го кадра на k
    cap = cv2.VideoCapture(video)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    time = get_file_processing(frame_count, x)
    messagebox.showinfo('Видео в процессе обработки...', f'Видео в процессе обработки... Подождите {time}.')

    for i in range(frame_count):
        ret, frame = cap.read()
        if ret:
            if i % x == 0:
                frame = cv2.resize(frame, (int(frame.shape[1] / k), int(frame.shape[0] / k)))
                cv2.imwrite(f'frames/frame{i}.jpg', frame)
        else:
            break
    cap.release()


    # process all the frames and store them in a directory
    # обработать все фреймы и сохранить их в каталоге
    if not os.path.exists('processed_cadrs'):
        os.makedirs('processed_cadrs')

    for i in range(0, frame_count, x):
        processed_img = cadrs_processing(str(f'frames/frame{i}.jpg'))
        processed_img.save(f'processed_cadrs/frame{i}.jpg', 'JPEG', quality=100)


    # combine all the processed frames into a video and display it
    # объединить все обработанные кадры в видео и отобразить его
    processed_frames = []
    for i in range(0, frame_count, x):
        img = cv2.imread(os.path.join(f'processed_cadrs/frame{i}.jpg'))
        height, width, layers = img.shape
        processed_frames.append(img)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video_writer = cv2.VideoWriter('output.mp4', fourcc, 15, (int(frame.shape[1]), int(frame.shape[0])))
    for frame in processed_frames:
        video_writer.write(frame)

    video_writer.release()
    os.startfile("output.mp4")

    try:
        mess = 'Траектория движения по кадрам:\n'
        for d1, d2, cadr in zip(dir, dir2, range(0, cadrs_id, 1)):
            mess += f'Object position on frame №{str(cadr)}: ({d1}, {d2})\n'
        file = open('log.txt', 'w')
        file.write(mess)
        file.close()
        messagebox.showinfo('log info','Информация о перемещении дрона находится в файле log.txt и выведена в консоль.')
        print(mess)
    except Exception as er:
        print('Many objects, so no logs!')
        print(er)



    try:
        shutil.rmtree('frames/')
    except:
        pass

    try:
        shutil.rmtree('processed_cadrs/')
    except:
        pass


# display a dialog box to select the file
# отобразить диалоговое окно для выбора файла
def main():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename()
    if file_path.endswith(('.jpg', '.jpeg', '.png')):
        photo_processing(file_path)
    elif file_path.endswith(('.mp4', '.avi', '.mov')):
        video_processing(file_path)
    try:
        shutil.rmtree('frames/')
    except:
        pass
    try:
        shutil.rmtree('processed_cadrs/')
    except:
        pass


if __name__ == '__main__':
    main()

# made by Danila Nab
# код написан Набойщиковым Данилой
