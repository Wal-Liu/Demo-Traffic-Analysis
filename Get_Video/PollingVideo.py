# snapshot_to_mjpeg.py
import cv2, time, threading, requests, numpy as np
from flask import Flask, Response, render_template_string
from link import serbiaCamURL as SOURCE

PERIOD = 0.24

app = Flask(__name__)
latest = None
lock = threading.Lock()

# Bộ nhớ đệm (double buffer)
frame_buffer = [None, None]
buffer_index = 0
lock = threading.Lock()

# Session để giữ kết nối
session = requests.Session()
session.headers.update({"Connection": "keep-alive"})


def fetch_frames():
    global buffer_index
    while True:
        start_time = time.time()
        try:
            resp = session.get(SOURCE, timeout=5)
            if resp.status_code == 200:
                img_arr = np.asarray(bytearray(resp.content), dtype=np.uint8)
                img = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

                if img is not None:
                    with lock:
                        buffer_index = (buffer_index + 1) % 2
                        frame_buffer[buffer_index] = img
        except Exception as e:
            print("Fetch error:", e)

        # Đợi cho đúng chu kỳ
        elapsed = time.time() - start_time
        time.sleep(max(0, PERIOD - elapsed))


def display_frames():
    last_index = -1
    while True:
        with lock:
            if frame_buffer[buffer_index] is not None and buffer_index != last_index:
                frame = frame_buffer[buffer_index]
                last_index = buffer_index
            else:
                frame = None

        if frame is not None:
            cv2.imshow("Live Stream", frame)

        if cv2.waitKey(1) == 27:  # ESC để thoát
            break


if __name__ == "__main__":
    threading.Thread(target=fetch_frames, daemon=True).start()
    display_frames()
    cv2.destroyAllWindows()
