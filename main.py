import requests
import base64
import time

def main():
    with open("assets/my_photo.jpg", "rb") as f:  # encoding image
        image_data = base64.b64encode(f.read()).decode()

    request_data = {
        "image": image_data,
        "texture": False,
        "seed": 42
    }
    response = requests.post("http://localhost:8081/send", json=request_data)  # make request
    task_id = response.json()["uid"]
    print(f"🚀 Task started, ID: {task_id}")

    while True:
        status_response = requests.get(f"http://localhost:8081/status/{task_id}")  # checks, if the image is ready
        status = status_response.json()
        
        if status["status"] == "completed": # if completed => download file
            model_data = base64.b64decode(status["model_base64"])
            with open("async_model.glb", "wb") as f:
                f.write(model_data) 
            print("✅ Model ready! \n:)")
            break
        elif status["status"] == "failed": # if failed => :(
            print("❌ Generation failed \n:(")
            break
        else:   # else => check, if is ready (or failed)
            print(f"⏳ Status: {status['status']}... waiting")
            time.sleep(10)

if __name__ == "__main__":
    main()