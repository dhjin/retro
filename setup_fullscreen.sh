#!/bin/bash
# Raspberry Pi 3 - Retro Chat Fullscreen Auto-start Setup

echo "══════════════════════════════════════════"
echo " Retro Terminal Chat - 전체화면 자동 시작"
echo "══════════════════════════════════════════"
echo ""

# 현재 사용자
USER_NAME=$(whoami)
HOME_DIR="/home/$USER_NAME"

echo "[1/6] 필요한 패키지 설치 중..."
sudo apt-get update -qq
sudo apt-get install -y python3 python3-tk xdotool

echo "[2/6] 실행 권한 설정 중..."
chmod +x "$HOME_DIR/retro_chat_fullscreen.py"

echo "[3/6] 시작 스크립트 생성 중..."
cat > "$HOME_DIR/start_retro_fullscreen.sh" << 'SCRIPT_EOF'
#!/bin/bash

# 디스플레이 환경 변수 설정
export DISPLAY=:0

# X 서버가 준비될 때까지 대기
echo "Waiting for X server..."
timeout=30
while ! xset q &>/dev/null; do
    sleep 1
    timeout=$((timeout - 1))
    if [ $timeout -le 0 ]; then
        echo "X server timeout"
        exit 1
    fi
done

# 추가 대기 (안정화)
sleep 3

# 화면 절전 비활성화
xset s off
xset -dpms
xset s noblank

# 마우스 커서 숨기기 (unclutter 사용 - 선택사항)
if command -v unclutter &> /dev/null; then
    unclutter -idle 0.1 -root &
fi

# Retro Chat 전체화면으로 실행
cd ~
python3 retro_chat_fullscreen.py &

# PID 저장
echo $! > /tmp/retro_chat.pid

wait
SCRIPT_EOF

chmod +x "$HOME_DIR/start_retro_fullscreen.sh"

echo "[4/6] 자동 시작 설정 중..."
mkdir -p "$HOME_DIR/.config/autostart"

cat > "$HOME_DIR/.config/autostart/retro-chat-fullscreen.desktop" << DESKTOP_EOF
[Desktop Entry]
Type=Application
Name=Retro Terminal Chat Fullscreen
Comment=Start Retro Terminal in fullscreen mode
Exec=$HOME_DIR/start_retro_fullscreen.sh
Terminal=false
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=5
DESKTOP_EOF

echo "[5/6] 화면 보호기 및 절전 비활성화..."
# LXDE/LXDE-Pi 환경 설정
if [ -f "$HOME_DIR/.config/lxsession/LXDE-pi/autostart" ]; then
    # 화면 보호기 비활성화
    if ! grep -q "@xset s off" "$HOME_DIR/.config/lxsession/LXDE-pi/autostart"; then
        echo "@xset s off" >> "$HOME_DIR/.config/lxsession/LXDE-pi/autostart"
        echo "@xset -dpms" >> "$HOME_DIR/.config/lxsession/LXDE-pi/autostart"
        echo "@xset s noblank" >> "$HOME_DIR/.config/lxsession/LXDE-pi/autostart"
    fi
fi

# lightdm 설정 (화면 끄기 방지)
if [ -f /etc/lightdm/lightdm.conf ]; then
    sudo bash -c 'grep -q "xserver-command=X -s 0 -dpms" /etc/lightdm/lightdm.conf || echo "xserver-command=X -s 0 -dpms" >> /etc/lightdm/lightdm.conf'
fi

echo "[6/6] unclutter 설치 (마우스 커서 자동 숨김)..."
sudo apt-get install -y unclutter

echo ""
echo "══════════════════════════════════════════"
echo " 설치 완료!"
echo "══════════════════════════════════════════"
echo ""
echo "✓ 설치된 항목:"
echo "  - retro_chat_fullscreen.py (전체화면 메인 애플리케이션)"
echo "  - start_retro_fullscreen.sh (시작 스크립트)"
echo "  - autostart/retro-chat-fullscreen.desktop (자동 시작)"
echo "  - 화면 절전 비활성화"
echo "  - 마우스 커서 자동 숨김"
echo ""
echo "🎮 사용 방법:"
echo "  • 수동 실행: python3 retro_chat_fullscreen.py"
echo "  • 자동 시작: 재부팅 시 전체화면으로 자동 실행"
echo "  • ESC 키: 애플리케이션 종료"
echo "  • F11 키: 전체화면 전환"
echo "  • ↑↓ 키: 명령어 히스토리"
echo ""
echo "💡 팁:"
echo "  • SSH로 접속하여 관리 가능"
echo "  • 'exit' 또는 'quit' 명령어로 종료"
echo "  • 'help' 명령어로 사용 가능한 명령어 확인"
echo ""

# 테스트 실행 옵션
read -p "지금 바로 테스트 실행하시겠습니까? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Retro Terminal Chat을 실행합니다..."
    python3 "$HOME_DIR/retro_chat_fullscreen.py"
else
    echo ""
    read -p "재부팅하시겠습니까? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "재부팅 중..."
        sleep 2
        sudo reboot
    else
        echo "완료! 다음 부팅 시 자동으로 실행됩니다."
    fi
fi
