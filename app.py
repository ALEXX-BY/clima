import os
import requests
from flask import Flask, render_template, request
from wand.image import Image
from wand.drawing import Drawing
from wand.color import Color
import math

# Inicialización de la aplicación Flask
app = Flask(__name__)

# Obtener la API Key desde la variable de entorno
API_KEY = os.getenv('OPENWEATHER_API_KEY')


def crear_sol(path="static/icons/sol.png"):
    with Image(width=200, height=200, background=Color('transparent')) as img:
        with Drawing() as draw:
            draw.fill_color = Color('#FFD93D')
            draw.circle((100, 100), (150, 100))

            draw.stroke_color = Color('#F39C12')
            draw.stroke_width = 6

            for i in range(12):
                angle = i * (math.pi / 6)
                x = 100 + 80 * math.cos(angle)
                y = 100 + 80 * math.sin(angle)
                draw.line((100, 100), (x, y))

            draw(img)
            img.save(filename=path)


def crear_nube(path="static/icons/nube.png"):
    with Image(width=220, height=150, background=Color('transparent')) as img:
        with Drawing() as draw:
            draw.fill_color = Color('#ECF0F1')

            draw.circle((70, 90), (110, 90))
            draw.circle((120, 70), (160, 70))
            draw.circle((170, 90), (210, 90))
            draw.rectangle(left=50, top=90, width=170, height=40)

            draw(img)
            img.save(filename=path)


def crear_lluvia(path="static/icons/lluvia.png"):
    with Image(width=220, height=200, background=Color('transparent')) as img:
        with Drawing() as draw:
            # Nube
            draw.fill_color = Color('#BDC3C7')
            draw.circle((80, 90), (120, 90))
            draw.circle((130, 70), (170, 70))
            draw.rectangle(left=60, top=90, width=140, height=40)

            # Gotas
            draw.stroke_color = Color('#3498DB')
            draw.stroke_width = 4

            for x in range(80, 180, 25):
                draw.line((x, 140), (x - 10, 180))

            draw(img)
            img.save(filename=path)


def get_weather(city):
    if not API_KEY:
        return {'error': 'La API Key de OpenWeatherMap no está configurada.'}

    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': city,
        'appid': API_KEY,
        'units': 'metric',
        'lang': 'es'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
    except requests.exceptions.RequestException:
        return {'error': 'Error al conectar con el servicio del clima.'}

    data = response.json()

    return {
        'ciudad': data['name'],
        'pais': data['sys']['country'],
        'temperatura': f"{data['main']['temp']:.1f}°C",
        'descripcion': data['weather'][0]['description'].capitalize(),
        'icono': data['weather'][0]['main'].lower(),
        'humedad': f"{data['main']['humidity']}%",
        'viento': f"{data['wind']['speed']:.2f} m/s",
        'presion': f"{data['main']['pressure']} hPa"
    }


@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error_msg = None

    if request.method == 'POST':
        city = request.form.get('city')
        if city:
            weather_data = get_weather(city)
            if 'error' in weather_data:
                error_msg = weather_data['error']
                weather_data = None
        else:
            error_msg = "Por favor, ingresa el nombre de una ciudad."

    return render_template('index.html', weather=weather_data, error=error_msg)


if __name__ == '__main__':
    os.makedirs("static/icons", exist_ok=True)

    crear_sol()
    crear_nube()
    crear_lluvia()

    app.run(host='0.0.0.0', port=5000, debug=True)
