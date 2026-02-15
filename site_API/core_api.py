import requests
import json


def get_weather_API(city):
    url_geocoder = "https://trueway-geocoding.p.rapidapi.com/Geocode"

    querystring_geocoder = {"address": city, "language": "ru"}

    headers_geocoder = {
        "X-RapidAPI-Key": "b909b3f325msha200cca9fe2d136p1ce064jsn2d5254f32a2b",
        "X-RapidAPI-Host": "trueway-geocoding.p.rapidapi.com"
    }

    response_geocoder = requests.get(url_geocoder, headers=headers_geocoder, params=querystring_geocoder)
    try:

        data = json.loads(response_geocoder.text)

        coord_lat = round(data['results'][0]['location']['lat'], 4)
        coord_lon = round(data['results'][0]['location']['lng'], 4)
        coordinates = f'{coord_lat},{coord_lon}'
        print(coordinates)

        url_weather = "https://weatherapi-com.p.rapidapi.com/forecast.json"

        querystring_weather = {"q":coordinates,"days":"3","lang":"ru"}

        headers_weather= {
                "X-RapidAPI-Key": "b909b3f325msha200cca9fe2d136p1ce064jsn2d5254f32a2b",
                "X-RapidAPI-Host": "weatherapi-com.p.rapidapi.com"
            }

        response_weather = requests.get(url_weather, headers=headers_weather, params=querystring_weather)
        print(f'{city} : Применение геокодера')

        return response_weather

    except:

        url_weather = "https://weatherapi-com.p.rapidapi.com/forecast.json"

        querystring_weather = {"q": city, "days": "3", "lang": "ru"}

        headers_weather = {
            "X-RapidAPI-Key": "b909b3f325msha200cca9fe2d136p1ce064jsn2d5254f32a2b",
            "X-RapidAPI-Host": "weatherapi-com.p.rapidapi.com"
        }

        response_weather = requests.get(url_weather, headers=headers_weather, params=querystring_weather)
        print(f'{city} : Применение встроенного поиска по городу')

        return response_weather