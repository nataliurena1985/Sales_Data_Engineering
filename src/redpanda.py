"""Integración con Redpanda Cloud (streaming de eventos de ventas).

Expone dos operaciones simples:
- publicar_evento(): enviar un evento al topic configurado.
- leer_mensajes(): leer los últimos mensajes del topic para mostrarlos en Streamlit.

Las credenciales se leen de .env / st.secrets / secrets.toml ( igual que Supabase ).
Nunca se guardan ni se imprimen en logs.
"""

from __future__ import annotations

import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any

# Reutilizamos el lector de configuración ya existente (.env -> st.secrets -> secrets.toml)
from src.supabase_db import _get_setting


def redpanda_configurado() -> bool:
    """True cuando están las variables mínimas para conectarse."""
    return all(
        [
            _get_setting("REDPANDA_BROKER"),
            _get_setting("REDPANDA_USER"),
            _get_setting("REDPANDA_PASSWORD"),
            _get_setting("REDPANDA_TOPIC"),
        ]
    )


def variables_faltantes() -> list[str]:
    claves = [
        "REDPANDA_BROKER",
        "REDPANDA_USER",
        "REDPANDA_PASSWORD",
        "REDPANDA_TOPIC",
    ]
    return [c for c in claves if not _get_setting(c)]


def _config_base() -> dict[str, str]:
    if not redpanda_configurado():
        raise RuntimeError(
            "Redpanda no configurado. Faltan: " + ", ".join(variables_faltantes())
        )
    return {
        "bootstrap.servers": _get_setting("REDPANDA_BROKER"),
        "security.protocol": "SASL_SSL",
        "sasl.mechanism": _get_setting("REDPANDA_MECHANISM", "SCRAM-SHA-256"),
        "sasl.username": _get_setting("REDPANDA_USER"),
        "sasl.password": _get_setting("REDPANDA_PASSWORD"),
    }


def get_consumer():
    """Consumer con un group.id nuevo por lectura (modo demo, sin commits)."""
    try:
        from confluent_kafka import Consumer
    except ImportError as e:
        raise RuntimeError(
            "Falta el paquete 'confluent-kafka'. Instalalo con: pip install confluent-kafka"
        ) from e

    cfg = _config_base()
    cfg.update(
        {
            "group.id": f"sales-data-demo-{uuid.uuid4()}",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "session.timeout.ms": "10000",
        }
    )
    return Consumer(cfg)


def get_producer():
    try:
        from confluent_kafka import Producer
    except ImportError as e:
        raise RuntimeError(
            "Falta el paquete 'confluent-kafka'. Instalalo con: pip install confluent-kafka"
        ) from e
    return Producer(_config_base())


def _decodificar(valor: Any) -> Any:
    if isinstance(valor, bytes):
        texto = valor.decode("utf-8", errors="replace")
    else:
        texto = str(valor)
    try:
        return json.loads(texto)
    except Exception:
        return {"raw": texto}


def leer_mensajes(max_mensajes: int = 10, timeout_seg: int = 12) -> list[dict[str, Any]]:
    """Lee los últimos mensajes del topic.

    Se posiciona al final de cada partición con `high - max_mensajes` para
    traer siempre los eventos más recientes, sin depender de offsets guardados.
    """
    from confluent_kafka import TopicPartition

    topic = _get_setting("REDPANDA_TOPIC")
    consumer = get_consumer()

    metadata = consumer.list_topics(topic, timeout=timeout_seg)
    tema = metadata.topics.get(topic)
    if tema is None or not tema.partitions:
        raise RuntimeError(f"El topic '{topic}' no existe o no tiene particiones.")

    asignaciones: list[Any] = []
    for particion in sorted(tema.partitions):
        low, high = consumer.get_watermark_offsets(
            TopicPartition(topic, particion), timeout=timeout_seg
        )
        if high is None or high <= low:
            continue
        inicio = max(low, high - max_mensajes)
        asignaciones.append(TopicPartition(topic, particion, inicio))

    if not asignaciones:
        return []

    consumer.assign(asignaciones)

    resultados: list[dict[str, Any]] = []
    limite = time.time() + timeout_seg
    while len(resultados) < max_mensajes and time.time() < limite:
        msg = consumer.poll(0.5)
        if msg is None:
            continue
        if msg.error():
            # EOF es normal cuando se consumió hasta el final de la partición.
            if getattr(msg.error(), "code", lambda: None)() == -191:
                continue
            raise RuntimeError(f"Error de Redpanda: {msg.error()}")

        clave = _decodificar(msg.key()) if msg.key() is not None else None
        resultados.append(
            {
                "particion": msg.partition(),
                "offset": msg.offset(),
                "clave": clave,
                "evento": _decodificar(msg.value()),
                "fecha_lectura": datetime.now(timezone.utc).isoformat(),
            }
        )

    consumer.close()
    return resultados


def publicar_evento(evento: dict[str, Any], clave: str | None = None) -> bool:
    """Publica un evento JSON en el topic configurado."""
    productor = get_producer()
    errores: list[str] = []

    def _entregado(err, msg):
        if err is not None:
            errores.append(str(err))

    valor = json.dumps(evento, ensure_ascii=False, default=str).encode("utf-8")
    productor.produce(
        _get_setting("REDPANDA_TOPIC"),
        key=clave.encode("utf-8") if clave else None,
        value=valor,
        on_delivery=_entregado,
    )
    productor.flush(15)
    if errores:
        raise RuntimeError("No se pudo publicar: " + "; ".join(errores))
    return True


def evento_ejemplo() -> dict[str, Any]:
    """Evento de prueba compatible con FactSales y con el dashboard streaming.

    Incluye los campos de negocio que usa el dashboard (producto/tienda/monto)
    y las claves de la tabla real de SQL Server.
    """
    ahora = datetime.now(timezone.utc)
    precio = 213.54
    cantidad = 1
    return {
        "OrderID": int(ahora.timestamp() * 1000) % 2_000_000_000,
        "DateKey": ahora.strftime("%Y-%m-%d"),
        "channelKey": 2,
        "StoreKey": 306,
        "ProductKey": 1155,
        "SalesQuantity": cantidad,
        "ReturnQuantity": 0,
        "producto": "Producto 1155",
        "tienda": "Tienda 306",
        "canal": "Online",
        "precio": precio,
        "cantidad": cantidad,
        "monto": round(precio * cantidad, 2),
        "timestamp": ahora.isoformat(),
        "origen": "streamlit-demo",
    }
