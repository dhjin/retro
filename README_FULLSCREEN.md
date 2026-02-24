# Retro Terminal Chat - 전체화면 자동 시작 버전

라즈베리파이 3 부팅 시 자동으로 전체화면 레트로 터미널이 실행됩니다.

## 🎯 주요 기능

### 전체화면 자동 시작
- **부팅 시 자동 실행**: 라즈베리파이 시작과 동시에 전체화면으로 실행
- **마우스 커서 숨김**: 더욱 레트로한 경험
- **화면 절전 비활성화**: 24/7 가동 가능

### 향상된 UI
- **박스 스타일 디자인**: 네온 그린 테두리
- **실시간 시계**: 상태바에 현재 시간 표시
- **명령어 히스토리**: ↑↓ 키로 이전 명령어 탐색
- **부팅 애니메이션**: 레트로 시스템 부팅 시퀀스

### 추가 명령어
```
help         - 도움말
clear, cls   - 화면 지우기
time, date   - 현재 시간
info         - 시스템 정보
quote        - 랜덤 명언
ascii, art   - ASCII 아트
echo <text>  - 텍스트 에코
reboot       - 터미널 재부팅
exit, quit   - 종료
```

## 📦 설치 방법

### 방법 1: 간단 설치 (autostart 방식)

```bash
cd ~
chmod +x setup_fullscreen.sh
./setup_fullscreen.sh
```

**특징:**
- 가장 간단한 설치
- 데스크톱 환경에서 자동 시작
- GUI 로그인 후 실행

### 방법 2: 고급 설치 (systemd 서비스)

```bash
cd ~
chmod +x setup_systemd.sh
./setup_systemd.sh
```

**특징:**
- 더 안정적
- 시스템 서비스로 관리
- 로그 관리 용이
- 자동 재시작 기능

**서비스 관리:**
```bash
# 시작
sudo systemctl start retro-chat

# 중지
sudo systemctl stop retro-chat

# 상태 확인
sudo systemctl status retro-chat

# 로그 확인
journalctl -u retro-chat -f

# 자동 시작 해제
sudo systemctl disable retro-chat
```

## 🚀 빠른 시작

### 1. 파일 복사
```bash
# SSH로 라즈베리파이 접속
ssh pi@raspberrypi.local

# 파일 업로드 (로컬에서)
scp retro_chat_fullscreen.py pi@raspberrypi.local:~/
scp setup_fullscreen.sh pi@raspberrypi.local:~/
```

### 2. 설치
```bash
chmod +x setup_fullscreen.sh
./setup_fullscreen.sh
```

### 3. 재부팅
```bash
sudo reboot
```

## ⌨️ 키보드 단축키

| 키 | 기능 |
|---|---|
| `Enter` | 메시지 전송 |
| `↑` | 이전 명령어 |
| `↓` | 다음 명령어 |
| `ESC` | 애플리케이션 종료 |
| `F11` | 전체화면 전환 |

## 🎨 커스터마이징

### 색상 테마 변경

`retro_chat_fullscreen.py` 파일의 `colors` 딕셔너리 수정:

```python
self.colors = {
    'bg': '#000000',       # 배경색
    'fg': '#00FF00',       # 텍스트 (그린)
    'prompt': '#00FFFF',   # 프롬프트 (시안)
    'system': '#FFFF00',   # 시스템 (노란색)
    'input_bg': '#001100', # 입력창
    'cursor': '#00FF00',   # 커서
    'border': '#00FF00'    # 테두리
}
```

**추천 테마:**

**Amber (호박색)**
```python
'bg': '#000000',
'fg': '#FFBF00',
'prompt': '#FFD700',
'border': '#FF8C00'
```

**Matrix**
```python
'bg': '#000000',
'fg': '#00FF41',
'prompt': '#008F11',
'border': '#00FF41'
```

**Ocean Blue**
```python
'bg': '#001F3F',
'fg': '#7FDBFF',
'prompt': '#39CCCC',
'border': '#0074D9'
```

**Cyberpunk**
```python
'bg': '#0a0e27',
'fg': '#FF006E',
'prompt': '#00F5FF',
'border': '#8338EC'
```

### 폰트 크기 조정

디스플레이 크기에 맞게:

```python
# 헤더
font=('Courier New', 14, 'bold')

# 메인 디스플레이
font=('Courier New', 16, 'bold')

# 입력
font=('Courier New', 18, 'bold')
```

## 🔧 문제 해결

### 부팅 시 실행 안됨

**1. 자동 로그인 확인:**
```bash
sudo raspi-config
# System Options -> Boot / Auto Login -> Desktop Autologin
```

**2. 로그 확인:**
```bash
# autostart 방식
cat ~/.xsession-errors

# systemd 방식
journalctl -u retro-chat -f
```

**3. X 서버 확인:**
```bash
echo $DISPLAY
# 출력: :0 또는 :0.0 이어야 함

xset q
# 에러 없이 출력되어야 함
```

### 화면이 꺼짐

화면 절전 다시 비활성화:
```bash
xset s off
xset -dpms
xset s noblank
```

영구 설정:
```bash
# ~/.config/lxsession/LXDE-pi/autostart 에 추가
@xset s off
@xset -dpms
@xset s noblank
```

### 마우스 커서가 보임

```bash
sudo apt-get install unclutter
unclutter -idle 0.1 -root &
```

### Tkinter 오류

```bash
sudo apt-get install --reinstall python3-tk
```

### 해상도 문제

`/boot/config.txt` 수정:
```bash
sudo nano /boot/config.txt

# 7인치 디스플레이 (800x480)
hdmi_group=2
hdmi_mode=87
hdmi_cvt=800 480 60 6 0 0 0

# 재부팅
sudo reboot
```

## 🌐 네트워크 기능 추가 (선택)

### SSH로 원격 제어

애플리케이션이 실행 중일 때도 SSH 접속 가능:
```bash
ssh pi@raspberrypi.local

# 실행 중인 프로세스 확인
ps aux | grep retro_chat

# 종료
pkill -f retro_chat_fullscreen.py

# 재시작
python3 ~/retro_chat_fullscreen.py &
```

### 챗봇 API 통합

OpenAI, Claude, 또는 로컬 LLM 연결:

```python
# process_command 함수에 추가
import requests

def process_command(self, command):
    # ... 기존 명령어 처리 ...
    
    else:
        # API 호출 예시
        try:
            response = requests.post(
                'http://localhost:5000/chat',
                json={'message': command}
            )
            answer = response.json()['response']
            self.add_message(f"[BOT] {answer}", 'system')
        except:
            self.add_message(f"[ECHO] {command}", 'system')
```

## 📊 성능 최적화

### 라즈베리파이 3 최적화

```bash
# GPU 메모리 증가
sudo raspi-config
# Performance Options -> GPU Memory -> 128

# Swap 크기 증가 (선택)
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# CONF_SWAPSIZE=1024
sudo dphys-swapfile setup
sudo dphys-swapfile swapon

# 불필요한 서비스 비활성화
sudo systemctl disable bluetooth
sudo systemctl disable cups
```

### Python 최적화

메모리 사용량 줄이기:
```python
# 메시지 히스토리 제한
MAX_HISTORY = 100  # 최근 100개만 보관

if len(self.message_history) > MAX_HISTORY:
    self.message_history = self.message_history[-MAX_HISTORY:]
```

## 💡 확장 아이디어

1. **GPIO 제어**: 라즈베리파이 핀 제어 명령어
2. **센서 데이터**: 온도, 습도 표시
3. **웹 대시보드**: Flask로 원격 모니터링
4. **음성 인식**: 마이크 입력 지원
5. **알림 시스템**: 이메일, Slack 알림
6. **데이터 로깅**: SQLite에 대화 기록
7. **테마 전환**: 실시간 색상 변경
8. **애니메이션**: 더 많은 ASCII 아트

## 🔒 보안 고려사항

키오스크 모드로 사용 시:
```bash
# 가상 키보드 차단
sudo apt-get remove --purge matchbox-keyboard

# Ctrl+Alt+F1~F6 가상 터미널 비활성화
# /etc/X11/xorg.conf 또는 xinit 설정 필요

# 특정 키 조합 비활성화
xmodmap -e "keycode 9 = "  # ESC 키 비활성화 (주의!)
```

## 📝 라이선스

MIT License - 자유롭게 사용 및 수정 가능

## 🤝 지원

문제가 있거나 개선 사항이 있다면 이슈를 등록해주세요!
