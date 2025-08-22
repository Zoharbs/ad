import socket
import threading
import cv2 as cv
import pickle
import struct

# ---------- Connect ----------
def create_client():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(("127.0.0.1", 8080))
    print("Client connected")
    return client_socket

# ---------- Send video frames ----------
def video_stream(client_socket):
    cap = cv.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open camera")
        return

    # Send initial handshake
    client_socket.sendall(b"HELLO")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # Show locally
        cv.imshow('Local Camera', frame)

        # Serialize frame
        data = pickle.dumps(frame)
        message = struct.pack("Q", len(data)) + data
        client_socket.sendall(message)

        if cv.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv.destroyAllWindows()

# ---------- Receive keyboard/mouse events ----------
def receive_events(client_socket):
    while True:
        try:
            data = client_socket.recv(1024)
            if not data:
                break
            msg = data.decode()
            print("Received from server:", msg)
        except Exception as e:
            print("Receive failed:", e)
            break

# ---------- Main ----------
if __name__ == "__main__":
    client_socket = create_client()

    # Start video stream in a thread
    threading.Thread(target=video_stream, args=(client_socket,), daemon=True).start()

    # Main thread handles events
    receive_events(client_socket)
