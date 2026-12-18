"""Productor / consumidor de ventas streaming.

Modos:

    python etl/stream_consumer.py --simular 5
        Genera eventos locales y los guarda en Supabase (no necesita Redpanda).

    python etl/stream_consumer.py --publicar 3
        Publica eventos de prueba en Redpanda.

    python etl/stream_consumer.py --max 10 --guardar
        Consume Redpanda y guarda cada venta en Supabase.

Las credenciales se leen de .env / Secrets. Nunca están en el código.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Permite ejecutar el script como `python etl/stream_consumer.py`
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.redpanda import (
    evento_ejemplo,
    leer_mensajes,
    publicar_evento,
    redpanda_configurado,
    variables_faltantes,
)
from src.supabase_db import registrar_venta_tiempo_real, supabase_configurado


def main() -> int:
    parser = argparse.ArgumentParser(description="Streaming de ventas con Redpanda")
    parser.add_argument("--max", type=int, default=10, help="mensajes a consumir")
    parser.add_argument("--timeout", type=int, default=12, help="segundos de espera")
    parser.add_argument("--guardar", action="store_true", help="guardar en Supabase")
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--simular", type=int, metavar="N", help="eventos locales -> Supabase")
    modo.add_argument("--publicar", type=int, metavar="N", help="eventos -> Redpanda")
    args = parser.parse_args()

    # Modo 1: simulación local (útil si Redpanda no está disponible)
    if args.simular:
        if not supabase_configurado():
            print("Supabase no configurado.")
            return 1
        guardados = 0
        for _ in range(args.simular):
            if registrar_venta_tiempo_real(evento_ejemplo()):
                guardados += 1
        print(f"Eventos simulados guardados en Supabase: {guardados}/{args.simular}")
        return 0 if guardados else 1

    if not redpanda_configurado():
        print("Faltan variables de Redpanda: " + ", ".join(variables_faltantes()))
        return 1

    # Modo 2: publicar en Redpanda
    if args.publicar:
        publicados = 0
        for _ in range(args.publicar):
            try:
                publicar_evento(evento_ejemplo(), clave="venta-demo")
                publicados += 1
            except Exception as e:
                print(f"Error al publicar: {e}")
                break
        print(f"Eventos publicados: {publicados}/{args.publicar}")
        return 0 if publicados else 1

    # Modo 3: consumir de Redpanda (y opcionalmente guardar)
    try:
        mensajes = leer_mensajes(max_mensajes=args.max, timeout_seg=args.timeout)
    except Exception as e:
        print(f"Error al leer Redpanda: {e}")
        return 1

    guardados = 0
    for m in mensajes:
        evento = m["evento"]
        if not isinstance(evento, dict):
            continue
        print(
            json.dumps(
                {
                    "particion": m["particion"],
                    "offset": m["offset"],
                    "evento": evento,
                },
                ensure_ascii=False,
                default=str,
            )
        )
        if args.guardar and registrar_venta_tiempo_real(evento):
            guardados += 1

    print(f"Mensajes leídos: {len(mensajes)}")
    if args.guardar:
        print(f"Guardados en Supabase: {guardados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
