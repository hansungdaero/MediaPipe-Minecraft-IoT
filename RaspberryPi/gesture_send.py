
import cv2
import mediapipe as mp
import socket
import json
import time


# nCube TAS 연결 정보
HOST = "127.0.0.1"
PORT = 3105

upload_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
upload_client.connect((HOST, PORT))

print("nCube 연결 성공!")


# Mobius 컨테이너로 데이터 전송
def send_cin(con, msg):

    cin = {
        'ctname': con,
        'con': msg
    }

    data = json.dumps(cin) + '<EOF>'
    upload_client.sendall(data.encode('utf-8'))

    print(f"[전송 완료] {con}: {msg}")


# 손가락 상태 판별
def get_finger_states(hand):

    wrist = hand[0]
    thumb_tip = hand[4]
    thumb_joint = hand[3]

    thumb_tip_dist = (
        (thumb_tip.x - wrist.x) ** 2 +
        (thumb_tip.y - wrist.y) ** 2
    ) ** 0.5

    thumb_joint_dist = (
        (thumb_joint.x - wrist.x) ** 2 +
        (thumb_joint.y - wrist.y) ** 2
    ) ** 0.5

    # 엄지 인식 기준 완화
    thumb = thumb_tip_dist > thumb_joint_dist * 1.05

    finger_pairs = [
        (8, 6),
        (12, 10),
        (16, 14),
        (20, 18)
    ]

    fingers = []

    for tip_id, joint_id in finger_pairs:

        tip = hand[tip_id]
        joint = hand[joint_id]

        tip_dist = (
            (tip.x - wrist.x) ** 2 +
            (tip.y - wrist.y) ** 2
        ) ** 0.5

        joint_dist = (
            (joint.x - wrist.x) ** 2 +
            (joint.y - wrist.y) ** 2
        ) ** 0.5

        fingers.append(tip_dist > joint_dist * 1.12)

    index, middle, ring, pinky = fingers

    return [thumb, index, middle, ring, pinky]


# 제스처 분류
def recognize_gesture(states):

    thumb, index, middle, ring, pinky = states

    if thumb and not index and not middle and not ring and not pinky:
        return "JUMP"

    elif index and not thumb and not middle and not ring and not pinky:
        return "HOTBAR 1"

    elif index and middle and not thumb and not ring and not pinky:
        return "HOTBAR 2"

    elif index and middle and ring and not thumb and not pinky:
        return "HOTBAR 3"

    elif not any(states):
        return "ATTACK"

    elif all(states):
        return "PLACE"

    else:
        return "UNKNOWN"


# 웹캠 연결
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("웹캠을 열 수 없습니다.")
    upload_client.close()
    exit()


BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path="hand_landmarker.task"
    ),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)


# 마지막으로 전송한 제스처
last_gesture = None

# 반복 전송 시간
last_repeat_time = 0
REPEAT_INTERVAL = 0.3


try:

    with HandLandmarker.create_from_options(options) as landmarker:

        timestamp = 0

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            timestamp += 33

            result = landmarker.detect_for_video(
                mp_image, timestamp
            )

            h, w, _ = frame.shape

            display_frame = cv2.flip(frame, 1)

            gesture_text = "RIGHT HAND NOT DETECTED"

            if result.hand_landmarks:

                for i, hand in enumerate(result.hand_landmarks):

                    handedness = result.handedness[i][0].category_name

                    if handedness == "Right":

                        states = get_finger_states(hand)
                        gesture_text = recognize_gesture(states)

                        for point in hand:

                            x = int((1 - point.x) * w)
                            y = int(point.y * h)

                            cv2.circle(
                                display_frame,
                                (x, y),
                                5,
                                (0, 255, 0),
                                -1
                            )

                        break

            # 제스처 전송
            if gesture_text in [
                "JUMP",
                "HOTBAR 1",
                "HOTBAR 2",
                "HOTBAR 3",
                "ATTACK",
                "PLACE"
            ]:

                current_time = time.monotonic()

                # 점프, 공격, 블록 설치는 유지하는 동안 반복 전송
                if gesture_text in ["JUMP", "ATTACK", "PLACE"]:

                    if (
                        gesture_text != last_gesture
                        or current_time - last_repeat_time >= REPEAT_INTERVAL
                    ):
                        send_cin("hand_gesture", gesture_text)
                        last_repeat_time = current_time

                # 핫바는 제스처가 변경될 때만 전송
                elif gesture_text != last_gesture:

                    send_cin("hand_gesture", gesture_text)

                last_gesture = gesture_text

            else:
                last_gesture = None
                last_repeat_time = 0

            cv2.putText(
                display_frame,
                gesture_text,
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Minecraft Gesture Send",
                display_frame
            )

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

finally:

    cap.release()
    cv2.destroyAllWindows()
    upload_client.close()

    print("nCube 연결 종료")
