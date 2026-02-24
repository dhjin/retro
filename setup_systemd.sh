#!/bin/bash
# Raspberry Pi 3 - Retro Chat as systemd service
# 더 안정적인 부팅 시 자동 실행

echo "══════════════════════════════════════════"
echo " Retro Terminal - systemd 서비스 설치"
echo "══════════════════════════════════════════"
echo ""

USER_NAME=$(whoami)
HOME_DIR="/home/$USER_NAME"

if [ "$USER_NAME" = "root" ]; then
    echo "⚠️  경고: root 사용자로 실행하지 마세요."
    echo "일반 사용자(pi 등)로 실행해주세요."
    exit 1
fi

echo "[1/5] 필수 패키지 설치..."
sudo apt-get update -qq
sudo apt-get install -y python3 python3-tk xdotool unclutter xinit

echo "[2/5] 실행 파일 권한 설정..."
chmod +x "$HOME_DIR/retro_chat_fullscreen.py"

echo "[3/5] systemd 서비스 파일 생성..."
sudo tee /etc/systemd/system/retro-chat.service > /dev/null << SERVICE_EOF
[Unit]
Description=Retro Terminal Chat Fullscreen
After=graphical.target
Wants=graphical.target

[Service]
Type=simple
User=$USER_NAME
Environment=DISPLAY=:0
Environment=XAUTHORITY=/home/$USER_NAME/.Xauthority
ExecStartPre=/bin/sleep 10
ExecStartPre=/bin/bash -c 'while ! xset q &>/dev/null; do sleep 1; done'
ExecStartPre=/usr/bin/xset s off
ExecStartPre=/usr/bin/xset -dpms
ExecStartPre=/usr/bin/xset s noblank
ExecStart=/usr/bin/python3 $HOME_DIR/retro_chat_fullscreen.py
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=graphical.target
SERVICE_EOF

echo "[4/5] 서비스 활성화..."
sudo systemctl daemon-reload
sudo systemctl enable retro-chat.service

echo "[5/5] 화면 설정..."
# 자동 로그인 설정 (raspi-config 방식)
if command -v raspi-config &> /dev/null; then
    echo "자동 로그인을 설정하려면 다음을 실행하세요:"
    echo "  sudo raspi-config"
    echo "  -> System Options -> Boot / Auto Login -> Desktop Autologin"
fi

# lightdm 자동 로그인 (선택사항)
if [ -f /etc/lightdm/lightdm.conf ]; then
    sudo bash -c "cat >> /etc/lightdm/lightdm.conf << LIGHTDM_EOF

[Seat:*]
autologin-user=$USER_NAME
autologin-user-timeout=0
xserver-command=X -s 0 -dpms
LIGHTDM_EOF"
fi

echo ""
echo "══════════════════════════════════════════"
echo " 설치 완료!"
echo "══════════════════════════════════════════"
echo ""
echo "✓ systemd 서비스가 설치되었습니다."
echo ""
echo "🔧 서비스 관리 명령어:"
echo "  • 서비스 시작:    sudo systemctl start retro-chat"
echo "  • 서비스 중지:    sudo systemctl stop retro-chat"
echo "  • 서비스 재시작:  sudo systemctl restart retro-chat"
echo "  • 서비스 상태:    sudo systemctl status retro-chat"
echo "  • 로그 확인:      journalctl -u retro-chat -f"
echo "  • 자동 시작 해제: sudo systemctl disable retro-chat"
echo ""
echo "📝 다음 단계:"
echo "  1. 자동 로그인 설정 (선택사항)"
echo "     sudo raspi-config"
echo "  2. 재부팅"
echo "     sudo reboot"
echo ""

read -p "지금 재부팅하시겠습니까? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "재부팅 중..."
    sleep 2
    sudo reboot
fi
