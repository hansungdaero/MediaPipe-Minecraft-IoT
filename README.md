# MediaPipe-Minecraft-IoT
**MediaPipe Hand Gesture based IoT Minecraft Control System**

## 1. Project Overview

본 프로젝트는 MediaPipe를 이용한 손 제스처 인식 기술과 IoT 통신 시스템을 연동하여 Minecraft를 제어하는 시스템입니다.

Raspberry Pi의 웹캠으로 사용자의 손동작을 인식하고, 인식된 제스처 데이터를 nCube와 Mobius 서버를 통해 Windows PC로 전달합니다. Windows PC에서는 수신한 데이터를 분석하여 Minecraft의 동작을 제어합니다.

## 2. System Architecture

- **Raspberry Pi 5**: 웹캠 영상 입력 및 손 제스처 인식
- **MediaPipe**: 손가락 관절 좌표를 이용한 제스처 판별
- **nCube**: 인식된 제스처 데이터 전송
- **Mobius**: oneM2M 기반 IoT 데이터 관리 및 MQTT 전달
- **Windows PC**: MQTT 데이터 수신 및 Minecraft 제어
- **Minecraft**: 손 제스처에 따른 게임 조작

## 3. Gesture Controls

| Hand Gesture | Action |
|---|---|
| Thumb Only | Jump |
| Index Finger | Hotbar Slot 1 |
| Index + Middle Fingers | Hotbar Slot 2 |
| Index + Middle + Ring Fingers | Hotbar Slot 3 |
| Closed Fist | Attack |
| Open Palm | Place Block |

## 4. Project Structure

```text
MediaPipe-Minecraft-IoT/
├── RaspberryPi/
│   └── gesture_send.py
├── Windows/
│   └── minecraft_control.py
└── nCube/
    └── conf.js
```

## 5. Requirements

- Raspberry Pi 5
- Logitech C920 Webcam
- Python 3
- OpenCV
- MediaPipe
- Paho MQTT
- PyAutoGUI
- Minecraft Java Edition
- Spigot Server with RaspberryJuice Plugin
- nCube and Mobius

## 6. Execution

1. Raspberry Pi에서 nCube를 실행합니다.
2. Windows PC에서 Mobius 서버와 Minecraft 서버를 실행합니다.
3. Windows PC에서 `minecraft_control.py`를 실행합니다.
4. Raspberry Pi에서 `gesture_send.py`를 실행합니다.
5. 웹캠에 손 제스처를 보여주면 Minecraft가 해당 동작을 수행합니다.

※ 실행 전 `conf.js`와 `minecraft_control.py`의 Mobius IP 주소를 실제 서버 환경에 맞게 설정해야 합니다.

## 7. Repository

Source code for the MediaPipe-based IoT Minecraft gesture control project.
