# matcher.py

waiting_users = {
    "sad": [],
    "happy": [],
    "angry": [],
    "motivated": []
}

def find_match(user_sid, emotion):
    """
    Returns matched user's sid or None
    """

    match_rules = {
        "sad": ["motivated"],
        "angry": ["motivated"],
        "happy": ["happy"],
        "motivated": ["sad", "angry"]
    }

    for target_emotion in match_rules.get(emotion, []):
        if waiting_users[target_emotion]:
            return waiting_users[target_emotion].pop(0)

    # No match found → add to waiting list
    waiting_users[emotion].append(user_sid)
    return None

def try_match():
    if len(waiting_users) < 2:
        return

    user1 = waiting_users.pop(0)
    user2 = waiting_users.pop(0)

    room_id = str(uuid.uuid4())

    join_room(room_id, sid=user1["sid"])
    join_room(room_id, sid=user2["sid"])

    socketio.emit("matched", {"room": room_id}, to=user1["sid"])
    socketio.emit("matched", {"room": room_id}, to=user2["sid"])