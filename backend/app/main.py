cat << 'EOF' > backend/app/main.py
import hashlib
import hmac
import secrets
from datetime import datetime, timezone

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from supabase import Client, create_client

from app.config import settings

supabase: Client = create_client(
    settings.SUPABASE_URL,
    settings.SUPABASE_SERVICE_ROLE_KEY,
)

app = FastAPI(title="Pulso API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class NuevaOrdenPulso(BaseModel):
    monto: float = Field(gt=0)
    nombre_espectador: str = Field(default="Anónimo", max_length=60)
    mensaje: str = Field(min_length=1, max_length=180)
    tipo_pulso: str = Field(default="estandar")


@app.get("/")
def salud():
    return {"sistema": "Pulso API", "estado": "en línea"}


@app.post("/api/pulsos")
def crear_orden_pulso(orden: NuevaOrdenPulso):
    datos = orden.model_dump()
    if not datos["nombre_espectador"].strip():
        datos["nombre_espectador"] = "Anónimo"

    datos["clave_rastreo"] = f"pulso_{secrets.token_urlsafe(16)}"

    try:
        respuesta = supabase.table("pagos").insert(datos).execute()
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"No se pudo registrar el pulso: {exc}",
        ) from exc

    return {"status": "pendiente", "pulso": respuesta.data[0]}


@app.post("/webhooks/pey")
async def recibir_webhook_pey(
    request: Request,
    x_pey_signature: str = Header(default=""),
):
    cuerpo_crudo = await request.body()

    firma_esperada = hmac.new(
        settings.PEY_WEBHOOK_SECRET.encode("utf-8"),
        cuerpo_crudo,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(firma_esperada, x_pey_signature):
        raise HTTPException(status_code=401, detail="Firma inválida")

    evento = await request.json()
    clave_rastreo = evento.get("clave_rastreo")
    estatus_pago = evento.get("status")

    if not clave_rastreo:
        raise HTTPException(status_code=400, detail="Falta clave_rastreo")

    if estatus_pago != "LIQUIDADO":
        return {"status": "ignorado", "motivo": "estado_no_liquidado"}

    actualizado = (
        supabase.table("pagos")
        .update(
            {
                "estado": "liquidado",
                "liquidado_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        .eq("clave_rastreo", clave_rastreo)
        .neq("estado", "liquidado")
        .execute()
    )

    if actualizado.data:
        return {"status": "ok"}

    existente = (
        supabase.table("pagos")
        .select("estado")
        .eq("clave_rastreo", clave_rastreo)
        .execute()
    )

    if not existente.data:
        raise HTTPException(status_code=404, detail="Orden no encontrada")

    return {"status": "ignorado", "motivo": "ya_liquidado"}
EOF
