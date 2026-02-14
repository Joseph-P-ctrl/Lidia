from pathlib import Path
import re
from collections import defaultdict, deque
from time import monotonic
import unicodedata

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Lidia Sánchez Freyre")

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=[
        "127.0.0.1",
        "localhost",
        "*.vercel.app",
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://127.0.0.1:8010",
        "http://127.0.0.1:8011",
        "http://127.0.0.1:8012",
        "http://localhost:8000",
        "https://lidia-sanchez-freyre.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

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
ATTENTION_HOURS = "Lunes a sábado, de 9:00 a. m. a 8:00 p. m."
CHAT_MAX_REQUESTS_PER_MINUTE = 20
chat_rate_limit: dict[str, deque[float]] = defaultdict(deque)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=240)


class ChatResponse(BaseModel):
    reply: str


def get_client_ip(request: Request) -> str:
    x_forwarded_for = request.headers.get("x-forwarded-for", "")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    if request.url.path == "/chat":
        now = monotonic()
        client_ip = get_client_ip(request)
        request_queue = chat_rate_limit[client_ip]

        while request_queue and now - request_queue[0] > 60:
            request_queue.popleft()

        if len(request_queue) >= CHAT_MAX_REQUESTS_PER_MINUTE:
            return JSONResponse(
                status_code=429,
                content={"detail": "Demasiadas solicitudes. Intenta nuevamente en un minuto."},
            )

        request_queue.append(now)

    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    return response


def normalize_text(value: str) -> str:
    stripped = unicodedata.normalize("NFD", value)
    without_accents = "".join(c for c in stripped if unicodedata.category(c) != "Mn")
    no_control = re.sub(r"[^\w\s,.!?áéíóúÁÉÍÓÚñÑ-]", "", without_accents)
    return re.sub(r"\s+", " ", no_control.lower()).strip()


def extract_name(value: str) -> str | None:
    match = re.search(r"(?:me\s+llamo|soy)\s+([A-Za-zÁÉÍÓÚáéíóúÑñ ]{2,40})", value, re.IGNORECASE)
    if not match:
        return None

    name = re.sub(r"\s+", " ", match.group(1)).strip(" .,!?")
    return name.title() if name else None


def chatbot_reply(user_message: str) -> str:
    text = normalize_text(user_message)
    user_name = extract_name(user_message)

    if not text:
        return "Cuéntame qué deseas consultar y te ayudo con precios, servicios o reserva de cita."

    if user_name:
        return (
            f"Encantado de atenderte, {user_name}. "
            "Si deseas, te comparto precios, horarios o te ayudo a separar tu cita ahora mismo."
        )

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
        return (
            "Hola, bienvenida(o). Soy el asistente de Lidia. "
            "Te puedo ayudar con precios, horarios y separación de cita."
        )

    if any(word in text for word in ["horario", "atienden", "atiende", "hora", "disponible"]):
        return (
            f"Nuestro horario de atención es: {ATTENTION_HOURS}. "
            "Si gustas, también puedo ayudarte a separar tu cita por WhatsApp."
        )

    if any(word in text for word in ["cita", "reserva", "separar", "whatsapp", "numero", "telefono"]):
        return (
            "Perfecto, así separas tu cita en 3 pasos:\n"
            "1) Escribe por WhatsApp indicando el servicio que deseas.\n"
            "2) La encargada te confirma disponibilidad y horario.\n"
            "3) Queda registrada tu cita y recibes indicaciones.\n"
            f"Enlace directo: {WHATSAPP_URL}"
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
        "Estoy para ayudarte. Puedes preguntarme por precios, servicios, horarios o cómo separar tu cita. "
        "Por ejemplo: 'horario', 'precios' o 'quiero reservar'."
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
