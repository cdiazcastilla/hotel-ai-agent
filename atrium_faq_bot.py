from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import requests
from datetime import datetime
import json
import difflib
import random

app = Flask(__name__)

GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzQutrW4xy2ETCG7FYkNd_pG9AGYEkUPHTAGRLvtbZRMMWFBtV4j48beyBCaBRQLfQYyg/exec"
GOOGLE_MAPS_API_KEY = "AIzaSyBbKTmhmzNoU1aMMhcILYuDNmltayF-CbM"

clientes = {}

# Coordenadas del hotel Atrium
HOTEL_LAT = 10.99383
HOTEL_LNG = -74.80950

# ------------------------
# Tus ubicaciones locales
# ------------------------
lugares_locales = {
    "comida": [
        {"nombre": "Sandwich Qbano", "lat": 10.99351, "lng": -74.80914},
        {"nombre": "Don Camarón", "lat": 10.99367, "lng": -74.80902},
        {"nombre": "Panadería 20 de Julio", "lat": 10.99286, "lng": -74.80893}
    ],
    "bailar": [
        {"nombre": "La Troja", "lat": 10.99387, "lng": -74.80910}
    ],
    "spa": [
        {"nombre": "Dubai Centro de Spa y Belleza", "lat": 10.99355, "lng": -74.80915}
    ],
    "compras": [
        {"nombre": "Tienda Ara", "lat": 10.99413, "lng": -74.80919}
    ],
    "droguería": [
        {"nombre": "Droguería Megafarma", "lat": 10.99472, "lng": -74.81004},
        {"nombre": "Farmatodo", "lat": 10.99367, "lng": -74.81025}
    ],
    "transporte": [
        {"nombre": "Estación de Joe (Transmetro)", "lat": 10.99531, "lng": -74.80742}
    ],
    "deporte": [
        {"nombre": "Estadio Romelio Martínez", "lat": 10.99394, "lng": -74.80681}
    ],
    "envíos": [
        {"nombre": "DHL Express", "lat": 10.99450, "lng": -74.80950}
    ]
}

# ------------------------
# Función Google Places
# ------------------------
def lugares_cercanos(lat, lng, tipo="restaurant", radio=500):
    url = (
        f"https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        f"?location={lat},{lng}&radius={radio}&type={tipo}&key={GOOGLE_MAPS_API_KEY}"
    )
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if data.get("status") != "OK":
            return []
        resultados = data.get("results", [])[:5]
        lugares = []
        for r in resultados:
            nombre = r.get("name", "Sin nombre")
            direccion = r.get("vicinity", "Sin dirección")
            rating = r.get("rating", "N/A")
            lugares.append({"nombre": nombre, "direccion": direccion, "rating": rating})
        return lugares
    except Exception as e:
        print("Error consultando Google Places:", e)
        return []

# ------------------------
# Función Google Directions
# ------------------------
def calcular_distancia(lat_dest, lng_dest):
    url = (
        f"https://maps.googleapis.com/maps/api/directions/json"
        f"?origin={HOTEL_LAT},{HOTEL_LNG}"
        f"&destination={lat_dest},{lng_dest}"
        f"&mode=walking&key={GOOGLE_MAPS_API_KEY}"
    )
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if data.get("status") != "OK":
            return None, None
        ruta = data["routes"][0]["legs"][0]
        distancia = ruta["distance"]["text"]
        duracion = ruta["duration"]["text"]
        return distancia, duracion
    except Exception as e:
        print("Error en Directions API:", e)
        return None, None

# ------------------------
# FAQs
# ------------------------
with open("faqs_atrium_plaza.json", "r", encoding="utf-8") as f:
    faq_data = json.load(f)["faqs"]

def buscar_faq_similitud(msg, umbral=0.6):
    msg_lower = msg.lower()
    mejor_score = 0
    mejor_respuesta = None
    for item in faq_data:
        posibles_frases = item.get("intents", []) + item.get("question_patterns", [])
        for frase in posibles_frases:
            score = difflib.SequenceMatcher(None, msg_lower, frase.lower()).ratio()
            if score > mejor_score:
                mejor_score = score
                mejor_respuesta = item["answer"]
    return mejor_respuesta if mejor_score >= umbral else None

# ------------------------
# Respuestas random
# ------------------------
respuestas_random = [
    "Gracias por tu mensaje 😃. Si quieres reservar escribe *reservar* 🏨",
    "Interesante 🤔. ¿Quieres que te ayude con una *reserva*?",
    "No estoy seguro de entenderte 😅, pero puedo ayudarte a reservar tu habitación si quieres.",
    "¡Qué bueno escucharte! 🎉 Si deseas hospedarte, escribe *reservar*."
]

# ------------------------
# Webhook principal
# ------------------------
@app.route("/webhook", methods=["POST"])
def webhook():
    incoming_msg = request.values.get("Body", "").strip()
    from_number = request.values.get("From", "").replace("whatsapp:", "").strip()

    print(f"[{datetime.now()}] Mensaje entrante: '{incoming_msg}' desde {from_number}")

    resp = MessagingResponse()
    msg = resp.message()

    if not from_number or not incoming_msg:
        msg.body("No se pudo procesar tu mensaje 😅")
        return str(resp)

    # --- BLOQUE: Lugares locales ---
    mensaje_lower = incoming_msg.lower()
    for categoria, sitios in lugares_locales.items():
        if categoria in mensaje_lower:
            texto = f"Estos son algunos lugares de *{categoria}* cerca del hotel 🏨:\n\n"
            for lugar in sitios:
                distancia, duracion = calcular_distancia(lugar["lat"], lugar["lng"])
                if distancia and duracion:
                    texto += f"- {lugar['nombre']} 📍 https://www.google.com/maps?q={lugar['lat']},{lugar['lng']}\n  🚶 {distancia} | ⏱️ {duracion}\n\n"
                else:
                    texto += f"- {lugar['nombre']} 📍 https://www.google.com/maps?q={lugar['lat']},{lugar['lng']}\n"
            msg.body(texto)
            return str(resp)

    # --- BLOQUE: Lugares cercanos con Google Places ---
    if "lugares" in mensaje_lower or "cerca" in mensaje_lower:
        try:
            resultados = lugares_cercanos(HOTEL_LAT, HOTEL_LNG, "restaurant", 500)
            if resultados:
                texto = "Aquí tienes algunos lugares cercanos 🍽️🏟️🛍️:\n\n"
                for lugar in resultados:
                    texto += f"- {lugar['nombre']} ({lugar['direccion']}) ⭐{lugar['rating']}\n"
                msg.body(texto)
            else:
                msg.body("No encontré lugares cercanos en este momento 😅")
        except Exception as e:
            print("Error consultando lugares:", e)
            msg.body("Hubo un problema al consultar lugares cercanos 😔")
        return str(resp)

    # --- BLOQUE: FAQ ---
    respuesta_faq = buscar_faq_similitud(incoming_msg)
    if respuesta_faq:
        msg.body(respuesta_faq)
        return str(resp)

    # --- BLOQUE MULTIMEDIA ---
    if "foto" in mensaje_lower:
        msg.body("Aquí tienes una foto del hotel 🏨✨")
        msg.media("https://drive.google.com/uc?export=download&id=1ijVmvy4XYLw9UzzMRCCrYaDySClsqrcd")
        return str(resp)

    elif "video" in mensaje_lower:
        msg.body("Aquí tienes nuestro video promocional 🎥")
        msg.media("https://drive.google.com/uc?export=download&id=1efgh5678VIDEOID")
        return str(resp)

    elif "pdf" in mensaje_lower or "brochure" in mensaje_lower:
        msg.body("Aquí tienes nuestro brochure 📑")
        msg.media("https://drive.google.com/uc?export=download&id=1ijkl9012PDFID")
        return str(resp)

    elif "audio" in mensaje_lower or "voz" in mensaje_lower:
        msg.body("Te comparto un mensaje de voz 🎤")
        msg.media("https://drive.google.com/uc?export=download&id=1mnop3456AUDIOID")
        return str(resp)

    # --- FLUJO DE RESERVAS ---
    if from_number not in clientes:
        clientes[from_number] = {"estado": "inicio"}
    estado = clientes[from_number]["estado"]

    if estado == "inicio":
        if "reservar" in mensaje_lower:
            msg.body("Claro 😃. Para ayudarte necesito tus datos.\n¿Cuál es tu nombre?")
            clientes[from_number]["estado"] = "pidiendo_nombre"
        else:
            msg.body(random.choice(respuestas_random))

    elif estado == "pidiendo_nombre":
        clientes[from_number]["nombre"] = incoming_msg
        msg.body("Perfecto 👍. ¿Me compartes tu número de teléfono?")
        clientes[from_number]["estado"] = "pidiendo_telefono"

    elif estado == "pidiendo_telefono":
        clientes[from_number]["telefono"] = incoming_msg
        msg.body("Genial 📱. ¿Y tu correo electrónico?")
        clientes[from_number]["estado"] = "pidiendo_correo"

    elif estado == "pidiendo_correo":
        clientes[from_number]["correo"] = incoming_msg

        # Enviar a Google Sheets
        data = {
            "tipo": "cliente",
            "nombre": clientes[from_number].get("nombre", ""),
            "telefono": clientes[from_number].get("telefono", ""),
            "correo": clientes[from_number].get("correo", ""),
            "observaciones": "Cliente desde WhatsApp"
        }
        try:
            r = requests.post(GOOGLE_SCRIPT_URL, json=data)
            print("DEBUG Google Sheets:", r.text)
        except Exception as e:
            print("Error al enviar a Google Sheets:", e)

        msg.body("¡Perfecto! 🎉 Tus datos fueron registrados.\nEl equipo de reservas te contactará pronto 📞.")
        clientes[from_number]["estado"] = "finalizado"

    elif estado == "finalizado":
        if "reservar" in mensaje_lower:
            msg.body("Vamos a iniciar una nueva reserva 😃.\n¿Cuál es tu nombre?")
            clientes[from_number]["estado"] = "pidiendo_nombre"
        else:
            msg.body("Ya registramos tus datos ✅. Si necesitas otra reserva, escribe *reservar* nuevamente.")

    return str(resp)

if __name__ == "__main__":
    app.run(port=5000, debug=True)
