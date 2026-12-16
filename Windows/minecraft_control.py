
import json
import pyautogui
import paho.mqtt.client as mqtt
from mcpi.minecraft import Minecraft

HOST = "192.168.219.117"
PORT = 1883
TOPIC = "/oneM2M/req/Mobius2/SAIDLab-Test/hand_gesture/json"

# Minecraft 연결 확인
mc = Minecraft.create()
print("Minecraft 연결 성공!")

pyautogui.FAILSAFE = True

last_gesture = None


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("MQTT 연결 성공!")
        client.subscribe(TOPIC)
        print("제스처 수신 대기 중...")


def on_message(client, userdata, msg):
    global last_gesture

    try:
        payload = json.loads(msg.payload.decode())
        cin = payload["pc"]["m2m:sgn"]["nev"]["rep"]["m2m:cin"]
        gesture = str(cin["con"]).strip()

        print("제스처:", gesture)

        # 점프, 공격, 블록 설치는 반복 수신될 때마다 실행
        if gesture == "JUMP":
            last_gesture = gesture
            pyautogui.press("space")
            return

        elif gesture == "ATTACK":
            last_gesture = gesture
            pyautogui.click(button="left")
            return

        elif gesture == "PLACE":
            last_gesture = gesture
            pyautogui.click(button="right")
            return

        # 핫바 제스처는 같은 동작이 반복되면 무시
        if gesture == last_gesture:
            return

        last_gesture = gesture

        if gesture == "HOTBAR 1":
            pyautogui.press("1")

        elif gesture == "HOTBAR 2":
            pyautogui.press("2")

        elif gesture == "HOTBAR 3":
            pyautogui.press("3")

    except Exception as e:
        print("처리 오류:", e)


client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="minecraft_gesture_control"
)

client.on_connect = on_connect
client.on_message = on_message

print("MQTT 서버 연결 중...")

try:
    client.connect(HOST, PORT, 60)
    client.loop_forever()

except KeyboardInterrupt:
    print("\n프로그램 종료")
    client.disconnect()
