# This code uses roboflow api, cv2 and tkinter for the target of looking for drons of videos and photos
# Этот код использует robotflow api, cv2 и tkinter для поиска фрагментов видео и фотографий
# Also you could fing version of this code for the Telegram bot API for more comfortable using and testing, but you can not send big files there
# Также вы могли бы найти версию этого кода для Telegram bot API для более удобного использования и тестирования, но вы не можете отправлять туда большие файлы

# import libs | Импорт библиотек
import shutil
from roboflow import Roboflow
from PIL import Image, ImageDraw, ImageFont
import cv2
import os
import telebot
import math
from config import BASE_DIR, ROBOFLOW_API_KEY, TELEGRAM_BOT_TOKEN

os.chdir(BASE_DIR)

# declaring variables | объявление переменных
roboflow_api = ROBOFLOW_API_KEY
telegram_api = TELEGRAM_BOT_TOKEN
# removed hardcoded Telegram token: '<removed-telegram-token>'
wait = True
cut_frames, size_k = 5, 2
px1, px2, py1, py2 = 0, 0, 0, 0
p_center = []
length, src = 0, ''
cadrs_id = 0
video_path = ''
dir = []
dir2 = []

# создаем объект бота
bot = telebot.TeleBot(telegram_api)

# declaring of the roboflow api object | объявление объекта roboflow api
try:
    if not roboflow_api:
        raise RuntimeError('Set ROBOFLOW_API_KEY in .env before running detection.')
    rf = Roboflow(api_key=roboflow_api)
    project = rf.workspace().project("drons-detection_ss-r5mpa")
    model = project.version(3).model
except Exception as er:
    print(er)
    model = None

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

def cadrs_processing(photo_path):
    global cadrs_id, px2, py1, py2, px1, p_center, direction1, direction2, dir
    if model is None:
        raise RuntimeError('Roboflow model is not initialized. Check ROBOFLOW_API_KEY in .env.')
    cadrs_id += 1
    # making prediction for proto on photo_path, confidence is percentage of the minimum coefficient for assigning an object to a class
    # составление предсказания для фото с путём photo_path, confidence это минимальный процент коэффициента для предписания объекта классу
    prediction = model.predict(photo_path, confidence=55, overlap=70).json()

    # declaring the image object and drawign object to visualize prediction
    # объявление объекта фотографии и объекта рисования для визуализации предсказания
    image = Image.open(photo_path)
    draw = ImageDraw.Draw(image)
    # checking if there are more than 1 object on the photo
    # проверка на наличия более, чем одного найденного объекта на фото
    if len(prediction['predictions']) > 1:
        prediction = model.predict(photo_path, confidence=51, overlap=55).json()
        print(prediction)
        for i in range(0, len(prediction['predictions']), 1):
            prediction = model.predict(photo_path, confidence=50, overlap=50).json()
            try:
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
                x1 = center[0] - (size[0] // 2) - 5
                y1 = center[1] - (size[1] // 2) - 5
                x2 = center[0] + (size[0] // 2) + 5
                y2 = center[1] + (size[1] // 2) + 5
                print(x1, y1)
                print(x2, y2)

                # choose the color of an object
                # выбор цвета объекта
                if class_id == 'bird':
                    color = 'blue'
                elif class_id == 'dron':
                    color = 'red'

                # drawing the rectangle and the class text and confidence
                # рисовать прямоугольник и написать текст и число
                draw.rectangle([x1, y1, x2, y2], outline=color)
                font = ImageFont.truetype("arial.ttf", 9)
                draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)
                i += 1
            except:
                print('no')

    else: # make the same but for 1 object | тоже самое, но для единичного объекта на фото
        try:
            print(prediction)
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
            font = ImageFont.truetype("arial.ttf", 10)

            draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)

            px1, px2, py1, py2 = x1, x2, y1, y2
        except:
            pass

    return image

# func for 1 photo quick processing | функция обработки одного фото
def photo_processing(photo_path):
    global color
    prediction = model.predict(photo_path, confidence=60, overlap=75).json()

    print(prediction)

    image = Image.open(photo_path)
    draw = ImageDraw.Draw(image)
    # checking if there are more than 1 object on the photo and all the same except saving and showing
    # проверка на наличия более, чем одного найденного объекта на фото
    if len(prediction['predictions']) > 1:
        try:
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

                try:
                    draw.rectangle([x1, y1, x2, y2], outline=color)
                    font = ImageFont.truetype("arial.ttf", 9)
                    draw.text((x1, y1 - 12), f"{class_id}: {round(confidence, 2)}", font=font, fill=color)
                except:
                    pass
        except:
            pass
    else:
        try:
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
        except:
            pass

    # saving the photo
    image.save('processed_photo.jpg', 'JPEG', quality=100)

    return 'processed_photo.jpg'

def video_processing(video, k, x):
    global height, width
    k = float(k)
    x = int(x)

    # create a directory to store the frames
    # # создайте каталог для хранения фреймов
    if not os.path.exists('frames'):
        os.makedirs('frames')

    # split the video into frames and resize every x-th frame by k
    # разделите видео на кадры и измените размер каждого x-го кадра на k
    cap = cv2.VideoCapture(video)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_paths = []
    for i in range(frame_count):
        ret, frame = cap.read()
        if ret:
            if i % x == 0:
                frame = cv2.resize(frame, (int(frame.shape[1] / k), int(frame.shape[0] / k)))
                frame_path = f'frames/frame{i}.jpg'
                cv2.imwrite(frame_path, frame)
                frame_paths.append(frame_path)
        else:
            break
    cap.release()

    if not frame_paths:
        raise RuntimeError('Не удалось извлечь кадры из видео.')

    # process all the frames and store them in a directory
    # обработать все фреймы и сохранить их в каталоге
    if not os.path.exists('processed_cadrs'):
        os.makedirs('processed_cadrs')

    processed_paths = []
    for frame_path in frame_paths:
        processed_img = cadrs_processing(frame_path)
        processed_path = f'processed_cadrs/{os.path.basename(frame_path)}'
        processed_img.save(processed_path, 'JPEG', quality=100)
        processed_paths.append(processed_path)

    # combine all the processed frames into a video and display it
    # объединить все обработанные кадры в видео и отобразить его
    processed_frames = []
    for processed_path in processed_paths:
        img = cv2.imread(processed_path)
        if img is None:
            continue
        height, width, layers = img.shape
        processed_frames.append(img)

    if not processed_frames:
        raise RuntimeError('Не удалось обработать кадры видео.')

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video_writer = cv2.VideoWriter('output.mp4', fourcc, 15, (width, height))
    for frame in processed_frames:
        video_writer.write(frame)
    video_writer.release()

    return 'output.mp4'

# функция для обработки команды /start
@bot.message_handler(commands=['start','help'])
def start(message):
    if message.text == '/start':
        bot.send_message(message.chat.id, "Привет! Я бот для обработки фото и видео. С помощью искусственного интеллекта я нахожу на фотографиях и видеороликах дронов, а ещё могут отличать их от птиц. Вот некоторые примеры. Можешь отправить их мне для обработки.")
        bot.send_media_group(message.chat.id,
                             [
                              telebot.types.InputMediaPhoto(open('content/examples/8.jpg', 'rb')),
                              telebot.types.InputMediaVideo(open('content/examples/2.mp4', 'rb')),
                              telebot.types.InputMediaVideo(open('content/examples/3.mp4', 'rb')),
                              telebot.types.InputMediaPhoto(open('content/examples/6.jpg', 'rb')),
                              telebot.types.InputMediaPhoto(open('content/examples/7.jpg', 'rb')),
                              ]
                             )
    elif message.text == '/help':
        bot.send_message(message.chat.id, "Также вы можете воспользоваться этой <a href='https://detect.roboflow.com/?model=drons-detection_ss-r5mpa&version=4&api_key=YOUR_ROBOFLOW_API_KEY'>web-страницей</a>. Все файлы проекта выгружены на это <a href = 'https://cloud.mail.ru/public/3wB8/dJUCkreiG'>облако</a>.", parse_mode='html')

# функция для обработки фото
@bot.message_handler(content_types=['photo'])
def photo(message):
    fileID = message.photo[-1].file_id
    file_info = bot.get_file(fileID)
    downloaded_file = bot.download_file(file_info.file_path)
    with open("image.jpg", 'wb') as new_file:
        new_file.write(downloaded_file)

    bot.send_message(message.chat.id, 'Фото обрабатывается...')
    a = photo_processing('image.jpg')
    bot.send_photo(message.chat.id, photo=open(a, "rb"))

# функция для обработки видео
@bot.message_handler(content_types=['video'])
def video(message):
    if True:
    #try:
        global wait, video_path
        video_id = message.video.file_id
        video_info = bot.get_file(video_id)
        video_path = video_info.file_path
        downloaded_file = bot.download_file(video_path)
        video_name = os.path.join(BASE_DIR, 'video.mp4')
        with open(video_name, 'wb') as new_file:
            new_file.write(downloaded_file)
        video_path = video_name
        bot.reply_to(message, f"Video saved at {video_path}")
        wait = True
        mess = f'Если видео слишком тяжелое или длинное, вы можете пожертвовать его качеством и количеством кадров, в ответ введите 2 числа без запятых через пробел, вот так: \n<i>10 2</i>\n\nГде 10 - число сокращения кадров, означающее, что из видео будет взят каждый 10 кадр, \nа 2 - число, обозначающее то, во сколько раз будет уменьшено разрешение видео. \n\nЕсли вы не хотите менять настройки видео, введите 1 1.\n\n <b>Обратите внимание!</b>\nНе реккомендуется изменять число <i>k - 2-ое число</i>, если у видео разрешение менее, чем 1000x500.\nНе реккомендуем ставить значение меньше 1.'
        bot.send_message(message.chat.id, mess, parse_mode='html')
    #except Exception as ex:
        #print(ex)
        #bot.send_message(message.chat.id, 'Видео очень большое! Попробуйте видео, размером поменьше или используйте версию для ПК.')

@bot.message_handler(content_types=['text'])
def text_reader(message):
    global video_path, dir, dir2, cadrs_id, wait
    if wait == True:
        try:
            x, k = str(message.text).split(' ')
            if int(x) < 1 or float(k) <= 0:
                raise ValueError
        except ValueError:
            bot.send_message(message.chat.id, 'Введите 2 числа через пробел, например: 10 2')
            return

        cap = cv2.VideoCapture(video_path)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()

        time = get_file_processing(frame_count, x)
        mess = f'Видео в процессе обработки... Подождите {time}.'
        bot.send_message(message.chat.id, mess)

        a = video_processing(video_path, k, x)

        with open(a, "rb") as processed_video:
            bot.send_video(message.chat.id, video=processed_video)
        try:
            mess = 'Траектория движения по кадрам:\n'
            for d1, d2, cadr in zip(dir, dir2, range(0, cadrs_id, 1)):
                mess += f'<i>Object position on frame №{str(cadr)}: ({d1}, {d2})</i>\n'
            file = open('log.txt', 'w')
            file.write(mess)
            file.close()
            file = open('log.txt', 'rb+')
            bot.send_message(message.chat.id, mess, parse_mode='html')
            bot.send_document(message.chat.id, file, caption='Вся информация о передвижении в файле log.txt.')
            file.close()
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

        wait = False
        video_path = ''
        dir = []
        dir2 = []
        cadrs_id = 0

# запускаем бота
if __name__ == '__main__':
    if not os.getenv('TELEGRAM_BOT_TOKEN'):
        raise RuntimeError('Set TELEGRAM_BOT_TOKEN in .env before running the Telegram bot.')
    bot.polling(skip_pending=False, none_stop=True, non_stop=True)
