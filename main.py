import requests
import base64
import time
import asyncio
from pathlib import Path
from loguru import logger
from datetime import datetime

logger.add(
    "logs/app.log", 
    format="{time:DD.MM.YYYY HH:mm:ss} | {level} | {message}",
    retention="7 days", 
    serialize=True
)

ESP32_URL = "http://192.168.1.109/capture"
SAVE_DIR = Path("assets/captured_photos")
SAVE_DIR.mkdir(exist_ok=True)
INTERVAL = 10

async def capture_photo():
  while True:
    try:
        response = requests.get(ESP32_URL)
        response.raise_for_status()

        filename = SAVE_DIR / f"photo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        filename.write_bytes(response.content)

        logger.success("Photo have been successfully captured")
    except requests.RequestException as e:
        logger.error("Photo have not been captured")

    await asyncio.sleep(INTERVAL)

async def main():
    task = asyncio.create_task(capture_photo())

    with open(SAVE_DIR, "rb") as f:  # encoding image  (photos are in assets/captured_photos)
        image_data = base64.b64encode(f.read()).decode()

    request_data = {
        "image": image_data,
        "texture": False,
        "seed": 42
    }
    response = requests.post("http://localhost:8081/send", json=request_data)  # make request
    task_id = response.json()["uid"]
    logger.info(f"Task started, ID: {task_id}")

    while True:
        status_response = requests.get(f"http://localhost:8081/status/{task_id}")  # checks, if the image is ready
        status = status_response.json()
        
        if status["status"] == "completed": # if completed => download file
            model_data = base64.b64decode(status["model_base64"])
            with open("async_model.glb", "wb") as f:
                f.write(model_data) 
            logger.info("3d object have been successfully made! :)")
            break
        elif status["status"] == "failed": # if failed => :(
            logger.error("Generation failed :(")
            break
        else:   # else => check, if is ready (or failed)
            logger.info(f"⏳ Status: {status['status']}... waiting")
            time.sleep(10)

    task.cancel()

if __name__ == "__main__":
    asyncio.run(main())