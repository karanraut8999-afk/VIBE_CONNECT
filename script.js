function detectEmotion() {
    let text = document.getElementById("userText").value.toLowerCase();
    let emotion = "neutral";

    if (text.includes("sad") || text.includes("lonely") || text.includes("cry")) {
        emotion = "sad";
    } else if (text.includes("angry") || text.includes("mad")) {
        emotion = "angry";
    } else if (text.includes("happy") || text.includes("excited")) {
        emotion = "happy";
    } else if (text.includes("anxious") || text.includes("worried")) {
        emotion = "anxious";
    }

    document.getElementById("result").innerText =
        "Detected Emotion: " + emotion.toUpperCase();

    // store emotion temporarily
    localStorage.setItem("emotion", emotion);

    // redirect after 2 sec
    setTimeout(() => {
        window.location.href = "chat.html";
    }, 2000);
}
socket.emit("detect_emotion", {
    sid: socket.id,
    text: userMessage
});