import requests
import time
import os

dotenv.load_dotenv()
API_KEY = os.getenv("API_KEY")
IMAGE_URL = "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?w=500&auto=format&fit=crop&q=60"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def create_task():
    print("🚀 Отправляем задачу на генерацию...")
    payload = {
        "model": "tripo-2.5",
        "type": "image_to_3d",
        "image": IMAGE_URL,
        "texture_format": "pbr"
    }
    
    response = requests.post("https://api.tripo3d.ai/v2/openapi/task", json=payload, headers=HEADERS)
    data = response.json()
    
    if data.get("code") == 0:
        task_id = data["data"]["task_id"]
        print(f"✅ Задача создана. ID: {task_id}")
        return task_id
    else:
        print(f"❌ Ошибка создания задачи: {data}")
        return None

def check_status(task_id):
    url = f"https://api.tripo3d.ai/v2/openapi/task/{task_id}"
    response = requests.get(url, headers=HEADERS)
    return response.json()

def download_model(model_url, filename="result.glb"):
    print(f"⬇️ Скачиваем модель в {filename}...")
    with requests.get(model_url, stream=True) as r:
        r.raise_for_status()
        with open(filename, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    print("🎉 Готово! Модель сохранена.")

def main():
    task_id = create_task()
    if not task_id:
        return

    print("⏳ Ожидаем завершения генерации (это займет 10-30 секунд)...")
    
    while True:
        time.sleep(5)
        status_data = check_status(task_id)
        
        if status_data.get("code") != 0:
            print(f"❌ Ошибка при проверке статуса: {status_data}")
            break
            
        task_status = status_data["data"]["status"]
        
        if task_status == "succeed":
            model_url = status_data["data"]["output"]["model"]
            download_model(model_url)
            break
        elif task_status == "failed":
            print("❌ Генерация провалилась. Проверь картинку или баланс.")
            break
        else:
            print(f"⏳ Статус: {task_status}... ждем дальше.")

if __name__ == "__main__":
    main()