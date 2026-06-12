import asyncio
import re
import json
import os
from pyrogram import Client, raw
from pyrogram.errors import FloodWait, BadRequest

# =====================================================================
# 🛠️ CONFIGURACIÓN DE TU API DE TELEGRAM Y ARCHIVO DE HISTORIAL
# =====================================================================
API_ID = int(os.getenv("API_ID", "1729362"))
API_HASH = os.getenv("API_HASH", "16a135e14b54acbb404995fcaf282d37")
HISTORIAL_FILE = "historial_clonacion.json"

def cargar_historial():
    """Carga el registro de mensajes clonados desde el archivo JSON."""
    if os.path.exists(HISTORIAL_FILE):
        try:
            with open(HISTORIAL_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Alerta: No se pudo leer el archivo de historial ({e}). Se creará uno nuevo.")
            return {}
    return {}

def guardar_historial(historial):
    """Guarda de forma segura el registro actual en el archivo JSON."""
    try:
        with open(HISTORIAL_FILE, "w", encoding="utf-8") as f:
            json.dump(historial, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"❌ Error al escribir en el archivo de historial: {e}")

def analizar_y_scrapear_enlace(entrada, es_tema=False):
    """
    Scrapea y desarma enlaces completos de Telegram, identificando
    canales, supergrupos privados/públicos y IDs de temas (topics).
    """
    entrada = entrada.strip()
    if not entrada:
        return None

    if (entrada.startswith('-') and entrada[1:].isdigit()) or entrada.isdigit():
        if es_tema:
            return int(entrada) if not entrada.startswith('-') else None
        return int(entrada)

    if 't.me/' in entrada or 'telegram.me/' in entrada:
        path = entrada.split('t.me/')[-1].split('telegram.me/')[-1]
        parts = [p for p in path.split('/') if p]

        if not parts:
            return None

        if parts[0] == 'c':
            if es_tema:
                if len(parts) >= 3 and parts[2].isdigit():
                    return int(parts[2])
                return None
            else:
                if len(parts) > 1:
                    cid = parts[1]
                    return int(cid if cid.startswith('-100') else f"-100{cid}")
                return None
        else:
            if es_tema:
                if len(parts) >= 2 and parts[1].isdigit():
                    return int(parts[1])
                return None
            else:
                return f"@{parts[0]}"

    if entrada.startswith('@'):
        return None if es_tema else entrada

    return None if es_tema else f"@{entrada}"

async def main():
    print("=====================================================")
    print("   CLONADOR CRONOLÓGICO POR TEMAS + CONTROL JSON     ")
    print("=====================================================\n")

    # Cargar base de datos local
    historial = cargar_historial()

    origen_raw = input("📡 Introduce el @username o ENLACE del grupo ORIGEN: ")
    destino_raw = input("📡 Introduce el @username o ENLACE del grupo DESTINO: ")
    tema_raw = input("📡 ID o ENLACE del Tema Destino (deja en blanco para auto-detectar): ").strip()

    ORIGEN_CHAT = analizar_y_scrapear_enlace(origen_raw, es_tema=False)
    DESTINO_CHAT = analizar_y_scrapear_enlace(destino_raw, es_tema=False)

    if not tema_raw:
        DESTINO_TOPIC = analizar_y_scrapear_enlace(destino_raw, es_tema=True)
    else:
        DESTINO_TOPIC = analizar_y_scrapear_enlace(tema_raw, es_tema=True)

    async with Client("sesion_pyrogram", api_id=API_ID, api_hash=API_HASH, sleep_threshold=60) as app:
        print("\n🔗 Conectado. Scrapeando información y vinculando sesiones...")

        origen_entidad = None
        destino_entidad = None

        async for dialog in app.get_dialogs():
            if origen_entidad and destino_entidad:
                break
            if isinstance(ORIGEN_CHAT, int) and dialog.chat.id == ORIGEN_CHAT:
                origen_entidad = dialog.chat
            if isinstance(DESTINO_CHAT, int) and dialog.chat.id == DESTINO_CHAT:
                destino_entidad = dialog.chat

        if not origen_entidad:
            try: origen_entidad = await app.get_chat(ORIGEN_CHAT)
            except Exception as e: print(f"❌ Error Origen: {e}"); return

        if not destino_entidad:
            try: destino_entidad = await app.get_chat(DESTINO_CHAT)
            except Exception as e: print(f"❌ Error Destino: {e}"); return

        print("✅ Estructura de chats validada.")

        # Preparar la subestructura del historial para este chat específico
        chat_origen_id_str = str(origen_entidad.id)
        if chat_origen_id_str not in historial:
            historial[chat_origen_id_str] = []

        if DESTINO_TOPIC:
            print(f"📦 OBJETIVO FIJO: Los archivos se forzarán al Tema ID: {DESTINO_TOPIC}")
        else:
            print("📦 OBJETIVO DINÁMICO: Se intentará replicar los temas de origen.")

        print("\n🔍 Scrapeando estructura de temas en el grupo Origen usando la API nativa...")

        temas_a_procesar = []
        try:
            peer_origen = await app.resolve_peer(origen_entidad.id)
            offset_topic = 0
            offset_id = 0
            offset_date = 0

            while True:
                resultado_foro = await app.invoke(
                    raw.functions.channels.GetForumTopics(
                        channel=peer_origen,
                        offset_date=offset_date,
                        offset_id=offset_id,
                        offset_topic=offset_topic,
                        limit=100
                    )
                )

                if not resultado_foro.topics:
                    break

                for topic in resultado_foro.topics:
                    nombre_tema = (topic.title or "").lower()

                    if any(palabra in nombre_tema for palabra in ["pedido", "peticion", "petición", "chat"]):
                        print(f"⏩ Omitiendo tema completo (Filtro Activo): '{topic.title}' (ID: {topic.id})")
                        continue

                    temas_a_procesar.append(topic)

                if len(resultado_foro.topics) < 100:
                    break

                ultimo_tema = resultado_foro.topics[-1]
                offset_topic = ultimo_tema.id
                offset_id = ultimo_tema.top_message

        except Exception as e:
            print(f"❌ Error crítico en el Scraping de temas nativo: {e}")
            print("Se procederá con la extracción general como alternativa.")

        contador_total = 0
        contador_lote = 0

        # CASO 1: Procesamiento por bloques de temas detectados
        if temas_a_procesar:
            print(f"\n📋 Se encontraron {len(temas_a_procesar)} temas válidos para clonar.")

            for topic in temas_a_procesar:
                print(f"\n📂 Procesando Tema: '{topic.title}' (ID: {topic.id})")

                mensajes_tema = []
                async for message in app.get_discussion_replies(origen_entidad.id, topic.id):
                    mensajes_tema.append(message)

                # Orden cronológico estricto (viejo a nuevo)
                mensajes_tema.reverse()
                print(f"📥 {len(mensajes_tema)} mensajes detectados en este tema. Validando duplicados...")

                if not mensajes_tema:
                    print("⏩ Tema vacío o sin mensajes procesables. Continuando...")
                    await asyncio.sleep(2)
                    continue

                for message in mensajes_tema:
                    # 🛂 VERIFICACIÓN DEL HISTORIAL JSON
                    if message.id in historial[chat_origen_id_str]:
                        continue  # Salta el mensaje silenciosamente porque ya fue enviado

                    if message.photo or message.sticker or message.audio or message.voice or message.animation:
                        continue

                    texto_analizar = (message.text or message.caption or "").lower()
                    if any(palabra in texto_analizar for palabra in ["pedido", "peticion", "petición", "catalogo", "catálogo"]):
                        continue

                    if not (message.video or message.document):
                        continue

                    tema_destino_final = DESTINO_TOPIC if DESTINO_TOPIC else message.reply_to_top_message_id

                    while True:
                        try:
                            await message.copy(
                                chat_id=destino_entidad.id,
                                reply_to_message_id=tema_destino_final
                            )
                            contador_total += 1
                            contador_lote += 1

                            # Actualizar y resguardar en el JSON inmediatamente
                            historial[chat_origen_id_str].append(message.id)
                            guardar_historial(historial)

                            print(f"   [{contador_total}] Elemento clonado -> Tema Destino: {tema_destino_final} (ID: {message.id})")

                            if contador_lote == 80:
                                print("⏳ Lote de 80 alcanzado. Pausa de seguridad de 30 segundos...")
                                await asyncio.sleep(30)
                                contador_lote = 0
                            else:
                                await asyncio.sleep(1.5)
                            break

                        except FloodWait as e:
                            print(f"⚠️ FloodWait de Telegram. Esperando {e.value} segundos...")
                            await asyncio.sleep(e.value)
                        except Exception as e:
                            print(f"❌ Error al copiar mensaje {message.id}: {e}")
                            await asyncio.sleep(2)
                            break

                print(f"✅ Tema '{topic.title}' finalizado. Pausa de cortesía...")
                await asyncio.sleep(5)

        # CASO 2: Fallback general lineal
        else:
            print("\n📥 Extrayendo historial de chat general de forma cronológica...")
            mensajes_chat = []
            async for message in app.get_chat_history(origen_entidad.id):
                mensajes_chat.append(message)

            mensajes_chat.reverse()

            for message in mensajes_chat:
                # 🛂 VERIFICACIÓN DEL HISTORIAL JSON
                if message.id in historial[chat_origen_id_str]:
                    continue

                if message.photo or message.sticker or message.audio or message.voice or message.animation:
                    continue

                texto_analizar = (message.text or message.caption or "").lower()
                if any(palabra in texto_analizar for palabra in ["pedido", "peticion", "petición", "catalogo", "catálogo"]):
                    continue

                if not (message.video or message.document):
                    continue

                tema_destino_final = DESTINO_TOPIC if DESTINO_TOPIC else message.reply_to_top_message_id

                while True:
                    try:
                        await message.copy(
                            chat_id=destino_entidad.id,
                            reply_to_message_id=tema_destino_final
                        )
                        contador_total += 1
                        contador_lote += 1

                        historial[chat_origen_id_str].append(message.id)
                        guardar_historial(historial)

                        print(f"[{contador_total}] Elemento clonado de manera lineal (ID: {message.id}).")

                        if contador_lote == 80:
                            await asyncio.sleep(30)
                            contador_lote = 0
                        else:
                            await asyncio.sleep(1.5)
                        break
                    except FloodWait as e:
                        await asyncio.sleep(e.value)
                    except Exception as e:
                        await asyncio.sleep(2)
                        break

        print(f"\n✅ Proceso terminado. Se copiaron {contador_total} nuevos elementos.")

if __name__ == '__main__':
    asyncio.run(main())
