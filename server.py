import pickle
import os

from flask import Flask
from flask_socketio import SocketIO, join_room, emit
import uuid
app = Flask(__name__)
socketio = SocketIO(app,cors_allowed_origins="*")

from matcher import find_match

app = Flask(__name__)
app.config["SECRET_KEY"] = "vibeconnect-secret"

# IMPORTANT: no eventlet
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

user_rooms = {}   # sid → room_id

@app.route("/")
def home():
    return "VibeConnect Backend Running 🚀"


@socketio.on("connect")
def handle_connect():
    print("User connected:", str(uuid.uuid4()))


@socketio.on("emotion")
def handle_emotion(data):
    user_sid = data["sid"]
    emotion = data["emotion"]

    match_sid = find_match(user_sid, emotion)

    if match_sid:
        room_id = str(uuid.uuid4())

        join_room(room_id, sid=user_sid)
        join_room(room_id, sid=match_sid)

        user_rooms[user_sid] = room_id
        user_rooms[match_sid] = room_id

        emit("matched", {"room": room_id}, room=room_id)
        print("Matched users in room:", room_id)
    else:
        emit("waiting", {"msg": "Waiting for match..."})


@socketio.on("message")
def handle_message(data):
    room = user_rooms.get(data["sid"])
    if room:
        emit("message", data["msg"], room=room)


@socketio.on("disconnect")
def handle_disconnect():
    print("User disconnected")

@socketio.on("connect")
def handle_connect():
    print("User connected:", request.sid)

if __name__ == "__main__":
    socketio.run(app, debug=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ML_PATH = os.path.join(BASE_DIR, "..", "ml")

model = pickle.load(open(os.path.join(ML_PATH, "model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(ML_PATH, "vectorizer.pkl"), "rb"))

    def predict_emotion(text):
    text_vec = vectorizer.transform([text])
    emotion = model.predict(text_vec)[0]
    return emotion

@socketio.on("detect_emotion")
def handle_detect_emotion(data):
    text = data["text"]
    sid = data["sid"]

    emotion = predict_emotion(text)

    emit("emotion_result", {
        "emotion": emotion
    }, to=sid)