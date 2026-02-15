import telebot
from site_API import core_api
import json
from database import core_database
from datetime import datetime

bot = telebot.TeleBot('хххх') # место установки токена

city_name_temp = ''


@bot.message_handler(commands=['help'])
def main(message):
    bot.send_message(message.chat.id, '/help - Помощь по командам(описание команд)\n/start - Начало работы с ботом\n/low - Минимальная температура воздуха в выбранном населенном пункте\n/high - Максиммальная температура воздуха в выбранном населенном пункте\n/custom - Погода на завтра/послезавтра в выбранном населенном пункте')


@bot.message_handler(commands=['start'])
def main(message):
    bot.send_message(message.chat.id, 'Привет {name}, укажите город в котором хотите узнать погоду'.format(name=message.from_user.first_name))
    bot.register_next_step_handler(message, get_weather)


@bot.message_handler(commands=['database'])
def main(message):
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton('Список пользователей', callback_data='users'))
    bot.send_message(message.chat.id, 'Вход в базу данных', reply_markup=markup)
    # bot.send_message(message.chat.id, core_database.callback())


@bot.message_handler(commands=['custom'])
def main(message):
    if city_name_temp:
        markup_3 = telebot.types.InlineKeyboardMarkup()
        button_1 = telebot.types.InlineKeyboardButton('Завтра', callback_data='tomorrow')
        button_2 = telebot.types.InlineKeyboardButton('Послезавтра', callback_data='day_after_tomorrow')
        markup_3.row(button_1, button_2)
        bot.send_message(message.chat.id, 'Выберите на какой день хотите посмотреть погоду', reply_markup=markup_3)
    else:
        bot.send_message(message.chat.id, 'Вы не ввели название населенного пункта. Пожалуйста, нажмите /start что бы указать населенный пункт')


@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == 'users':
        bot.send_message(call.message.chat.id, core_database.open_database())
    if call.data == 'new_city':
        message = bot.send_message(call.message.chat.id, 'Пожалуйста, введите новый населенный пункт')
        bot.register_next_step_handler(message, get_weather)
    if call.data == 'end_work':
        bot.send_message(call.message.chat.id, '{name}, Спасибо! Хорошего времени суток!'.format(name=call.from_user.first_name))
    if call.data == 'tomorrow':
        bot.send_message(call.message.chat.id, get_weather_tomorrow(call.message, list_index=1))
        markup_2 = telebot.types.InlineKeyboardMarkup()
        button_1 = telebot.types.InlineKeyboardButton('Да', callback_data='new_city')
        button_2 = telebot.types.InlineKeyboardButton('Нет', callback_data='end_work')
        markup_2.row(button_1, button_2)
        bot.send_message(call.message.chat.id, 'Хотите посмотреть погоду в другом населенном пункте?', reply_markup=markup_2)
    if call.data == 'day_after_tomorrow':
        bot.send_message(call.message.chat.id, get_weather_tomorrow(call.message, list_index=2))
        markup_2 = telebot.types.InlineKeyboardMarkup()
        button_1 = telebot.types.InlineKeyboardButton('Да', callback_data='new_city')
        button_2 = telebot.types.InlineKeyboardButton('Нет', callback_data='end_work')
        markup_2.row(button_1, button_2)
        bot.send_message(call.message.chat.id, 'Хотите посмотреть погоду в другом населенном пункте?', reply_markup=markup_2)

# @bot.message_handler(commands=['databaseopen'])
# def main(message):
#     info_database = core_database.callback()
#     bot.send_message(message.chat.id, 'Выполняю вход в базу данных')
#     bot.send_message(message.chat.id, info_database)


@bot.message_handler(commands=['low'])
def main(message):
    date_now = datetime.now()
    res = core_api.get_weather_API(city_name_temp)
    if res.status_code == 200:
        data = json.loads(res.text)
        temperature_air_min = data["forecast"]["forecastday"][1]["day"]['mintemp_c']
        print(city_name_temp, temperature_air_min)
        bot.send_message(message.chat.id, 'Минимальная температура в населенном пункте {city} {date} равна {min_temp}°C'.format(
                                        city=city_name_temp,
                                        date=date_now.strftime("%d.%m.%Y"),
                                        min_temp=temperature_air_min))
    else:
        bot.send_message(message.chat.id, 'Вы не ввели название населенного пункта. Пожалуйста, нажмите /start что бы указать населенный пункт')


@bot.message_handler(commands=['high'])
def main(message):
    date_now = datetime.now()
    res = core_api.get_weather_API(city_name_temp)
    if res.status_code == 200:
        data = json.loads(res.text)
        temperature_air_max = data["forecast"]["forecastday"][1]["day"]['maxtemp_c']
        bot.send_message(message.chat.id, 'Максимальная температура в населенном пункте {city} {date} равна {min_temp}°C'.format(
                                            city=city_name_temp,
                                            date=date_now.strftime("%d.%m.%Y"),
                                            min_temp=temperature_air_max))
    else:
        bot.send_message(message.chat.id, 'Вы не ввели название населенного пункта. Пожалуйста, нажмите /start что бы указать населенный пункт')


@bot.message_handler()
def info(message):
    if message.text.lower() in ['привет', 'hello', 'privet']:
        bot.send_message(message.chat.id, 'Привет {name}, укажите населенный пункт в котором хотите узнать погоду'.format(name=message.from_user.first_name))
        bot.register_next_step_handler(message, get_weather)


@bot.message_handler()
def rename_city(message):
    if message.text.lower() in ['да', 'Да', 'Yes']:
        bot.send_message(message.chat.id, 'Пожалуйста, введите город')
        bot.register_next_step_handler(message, get_weather)


@bot.message_handler()
def get_weather_tomorrow(message, list_index=None):
    global city_name_temp
    city = city_name_temp
    day_count_text = ''
    if list_index == 1:
        day_count_text = 'Завтра'
    elif list_index == 2:
        day_count_text = 'Послезавтра'
    res = core_api.get_weather_API(city)
    if res.status_code == 200:
        data = json.loads(res.text)
        sky_status = data["forecast"]['forecastday'][list_index]['day']['condition']['text']
        location = 'Местонахождение населенного пункта: {location}\n'.format(location=data["location"]["country"])
        city_name_to_reply_bot = "{Day} в населенном пункте {city} {sky_status}\n".format(city=city.title(),
                                                                                          Day=day_count_text,
                                                                                          sky_status=sky_status.lower())
        temperature_air_max = 'Температура воздуха максимальная: {temp}°C\n'.format(temp=data["forecast"]['forecastday'][list_index]['day']['maxtemp_c'])
        temperature_air_min = 'Температура воздуха минимальная: {temp}°C\n'.format(temp=data["forecast"]['forecastday'][list_index]['day']['mintemp_c'])
        wind_kph = 'Скорость ветра до {kph} км/ч\n'.format(kph=data["forecast"]['forecastday'][list_index]['day']['maxwind_kph'])
        response_to_bot = (location + city_name_to_reply_bot + temperature_air_max + temperature_air_min + wind_kph)
        return response_to_bot

@bot.message_handler(content_types=['text'])
def get_weather(message):
    core_database.append_to_data_base(message)
    global city_name_temp
    city = message.text.strip().title()
    city_name_temp = city
    res = core_api.get_weather_API(city)
    if res.status_code == 200:
        data = json.loads(res.text)
        # with open('data.json', 'w', encoding='utf-8') as file:
        #     json.dump(data, file, indent=4)
        location = 'Местонахождение населенного пункта: {location}\n'.format(location=data["location"]["country"])
        sky_status = data["current"]["condition"]['text']
        city_name_to_reply_bot = "Сейчас в населенном пункте {city} {sky_status}\n".format(city=city.title(), sky_status=sky_status.lower())
        temperature_air_now = 'Температура воздуха сейчас: {temp}°C\n'.format(temp=data["current"]['temp_c'])
        humidity = 'Текущая влажность воздуха {humidity}%\n'.format(humidity=data["current"]['humidity'])
        wind_kph = 'Скорость ветра до {kph} км/ч\n'.format(kph=data["current"]['wind_kph'])
        gust_kph = 'Порывы ветра до {kph} км/ч\n'.format(kph=data["current"]['gust_kph'])
        response_to_bot = (location + city_name_to_reply_bot + temperature_air_now + humidity + wind_kph + gust_kph)
        bot.reply_to(message, response_to_bot)
        markup_2 = telebot.types.InlineKeyboardMarkup()
        button_1 = telebot.types.InlineKeyboardButton('Да', callback_data='new_city')
        button_2 = telebot.types.InlineKeyboardButton('Нет', callback_data='end_work')
        markup_2.row(button_1, button_2)
        bot.send_message(message.chat.id, 'Хотите посмотреть погоду в другом населенном пункте?', reply_markup=markup_2)
    else:
        bot.reply_to(message, 'Населенный пункт указан не верно')
        bot.send_message(message.chat.id, 'Пожалуйста, укажите населенный пункт еще раз')
        bot.register_next_step_handler(message, get_weather)




bot.polling(none_stop=True)

