from flask import Flask, request
import os
import time

app = Flask(__name__)

SAVE_DIR = os.path.join(os.path.dirname(__file__), '..', 'training_data')

@app.route('/upload', methods=['POST'])
def upload():
    image_data = request.data
    if not image_data:
        return 'No data received', 400

    filename = f"image_{int(time.time())}.jpg"
    save_path = os.path.join(SAVE_DIR, filename)

    with open(save_path, 'wb') as f:
        f.write(image_data)

    print(f"Saved {len(image_data)} bytes → {filename}")
    return 'OK', 200

if __name__ == '__main__':
    print(f"Saving images to: {os.path.abspath(SAVE_DIR)}")
    print("Waiting for images from XIAO...")
    app.run(host='0.0.0.0', port=5000)
