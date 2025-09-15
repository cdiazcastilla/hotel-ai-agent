
PARA PROBARLO: +1 415 523 8886

with code: join flow-atom


# Hotel Atrium AI Bot

Este proyecto es un **chatbot para hotel** desarrollado con **Flask** y **Twilio WhatsApp API**.  
El bot responde consultas frecuentes, comparte información multimedia, sugiere lugares cercanos al hotel usando **Google Maps API**, y gestiona un flujo de **reservas de huéspedes** con registro automático en **Google Sheets**.

---

## Funcionalidades principales
-  Recomendación de lugares cercanos (comida, transporte, compras, etc.).
-  Integración con **Google Places API** y **Google Directions API** para calcular distancias y mostrar rutas.
-  Soporte de **FAQ** con similitud de texto usando `difflib`.
-  Envío de **multimedia** (fotos, videos, PDF, audios) a los clientes.
-  Flujo de **reservas**:
  - Solicita nombre, teléfono y correo.
  - Envía los datos a un Google Sheet mediante un Google Apps Script.
  - Confirma al cliente y guarda el estado de la conversación.
-  Respuestas aleatorias cuando no entiende un mensaje.
-  Conexión directa con Twilio WhatsApp.

---

##  Tecnologías usadas
- [Python 3.x](https://www.python.org/)
- [Flask](https://flask.palletsprojects.com/)
- [Twilio](https://www.twilio.com/) (WhatsApp API)
- [Google Maps API](https://developers.google.com/maps/documentation)
- [Google Apps Script + Sheets](https://developers.google.com/apps-script)

---

## Estructura del proyecto
hotel-ai-agent/
│── main.py # Código principal (Flask + Twilio)
│── faqs_atrium_plaza.json # Archivo con preguntas frecuentes
│── requirements.txt # Dependencias del proyecto
│── README.md # Documentación



---

## Instalación y ejecución
1. Clonar el repositorio:
   ```bash
   git clone https://github.com/cdiazcastilla/hotel-ai-agent.git
   cd hotel-ai-agent

## Crear entorno virtual 
python -m venv venv
venv\Scripts\activate   # En Windows
source venv/bin/activate  # En Linux/Mac

## Instalar dependencias
pip install -r requirements.txt

## Crear el archivo requirements.txt (si no existe):
Flask
requests
twilio

## Ejecutar el servidor flask 
python main.py

Configurar el webhook de Twilio apuntando a:
https://cf313f39285c.ngrok-free.app/webhook



Variables importantes

GOOGLE_SCRIPT_URL → endpoint de Google Apps Script para guardar reservas en Google Sheets.

GOOGLE_MAPS_API_KEY → API key de Google Maps (Places + Directions).

Coordenadas fijas del hotel (HOTEL_LAT, HOTEL_LNG).






