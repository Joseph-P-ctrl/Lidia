from pathlib import Path
import re
import unicodedata

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Lidia Sánchez Freyre")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

SERVICES = [
    {
        "name": "Tirada de cartas simple",
        "price": "S/ 70",
        "description": "Lectura breve para una consulta puntual y orientación inmediata.",
    },
    {
        "name": "Tirada de cartas a profundidad",
        "price": "S/ 110",
        "description": "Análisis completo de situación sentimental, laboral y espiritual.",
    },
    {
        "name": "Curaciones con acompañamiento (15 días)",
        "price": "Desde S/ 280",
        "description": "Seguimiento diario, limpiezas energéticas y guía personalizada.",
    },
    {
        "name": "Limpieza energética",
        "price": "S/ 150",
        "description": "Armonización del aura y desbloqueo de carga negativa acumulada.",
    },
    {
        "name": "Amarre espiritual",
        "price": "Desde S/ 350",
        "description": "Trabajo espiritual personalizado según el caso y evaluación previa.",
    },
]

WHATSAPP_NUMBER = "51954837316"
WHATSAPP_URL = f"https://wa.me/{WHATSAPP_NUMBER}?text=Hola%20Lidia,%20quiero%20separar%20una%20cita"


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


def normalize_text(value: str) -> str:
    stripped = unicodedata.normalize("NFD", value)
    without_accents = "".join(c for c in stripped if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", without_accents.lower()).strip()


def chatbot_reply(user_message: str) -> str:
    text = normalize_text(user_message)

    if not text:
        return "Cuéntame qué deseas consultar y te ayudo con precios, servicios o reserva de cita."

    if any(word in text for word in ["precio", "precios", "costo", "cuanto", "tarifa"]):
        return (
            "Estos son los precios actuales:\n"
            "• Tirada de cartas simple: S/ 70\n"
            "• Tirada de cartas a profundidad: S/ 110\n"
            "• Curaciones con acompañamiento (15 días): desde S/ 280\n"
            "• Limpieza energética: S/ 150\n"
            "• Amarre espiritual: desde S/ 350"
        )

    if any(word in text for word in ["hola", "buenas", "saludos"]):
        return "Hola. Soy el asistente de Lidia. Te puedo ayudar con precios, servicios y cómo separar tu cita."

    if any(word in text for word in ["cita", "reserva", "separar", "whatsapp", "numero", "telefono"]):
        return (
            "Para separar tu cita escribe directo al WhatsApp 954 837 316: "
            f"{WHATSAPP_URL}"
        )

    if "simple" in text or "tirada" in text:
        return "La tirada simple cuesta S/ 70 e incluye orientación puntual para tu consulta."

    if "profund" in text:
        return "La tirada a profundidad cuesta S/ 110 y analiza amor, trabajo y energía espiritual."

    if "curacion" in text or "sanacion" in text:
        return "Las curaciones con acompañamiento por 15 días van desde S/ 280, según evaluación del caso."

    if "amarre" in text:
        return "El amarre espiritual inicia desde S/ 350 y se personaliza según cada situación."

    return (
        "Puedo ayudarte con: precios, tipos de tiradas, curaciones y reserva de cita por WhatsApp. "
        "Escríbeme por ejemplo: 'precios' o 'quiero separar cita'."
    )


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "services": SERVICES,
            "name": "Lidia Sánchez Freyre",
            "phone_display": "954 837 316",
            "phone_whatsapp": WHATSAPP_NUMBER,
            "whatsapp_url": WHATSAPP_URL,
        },
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    return ChatResponse(reply=chatbot_reply(payload.message))
