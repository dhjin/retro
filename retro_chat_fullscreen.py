#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Retro Terminal Chat Application for Raspberry Pi 3
Full-screen auto-start version
Optimized for 7-inch display (800x480)
"""
import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime
import random
import sys

class RetroChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RETRO TERMINAL v1.0")

        # 전체화면으로 시작
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg='#000000', cursor='none')  # 마우스 커서 숨김

        # 화면 크기 자동 감지
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # ESC 키로 종료 가능
        self.root.bind('<Escape>', self.quit_app)
        self.root.bind('<F11>', self.toggle_fullscreen)

        # 레트로 컬러 스킴
        self.colors = {
            'bg': '#000000',           # 검정 배경
            'fg': '#00FF00',           # 녹색 텍스트 (classic terminal)
            'prompt': '#00FFFF',       # 시안 (프롬프트)
            'system': '#FFFF00',       # 노란색 (시스템 메시지)
            'input_bg': '#001100',     # 어두운 녹색 (입력창)
            'cursor': '#00FF00',
            'border': '#00FF00'
        }

        # 메시지 히스토리
        self.message_history = []
        self.history_index = 0

        self.setup_ui()
        self.show_boot_sequence()

    def setup_ui(self):
        """UI 구성"""
        # 전체 컨테이너
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # ====== 헤더 영역 ======
        header_frame = tk.Frame(main_container, bg=self.colors['bg'])
        header_frame.pack(fill='x', pady=(0, 10))

        # 헤더 박스
        header_lines = [
            "╔══════════════════════════════════════════════════════════════════╗",
            "║                  RETRO TERMINAL CHAT SYSTEM v1.0                ║",
            "║                     Raspberry Pi 3 Edition                      ║",
            "╚══════════════════════════════════════════════════════════════════╝"
        ]
        for line in header_lines:
            label = tk.Label(
                header_frame,
                text=line,
                font=('Courier New', 14, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['border']
            )
            label.pack(anchor='center')

        # ====== 메인 디스플레이 영역 ======
        display_frame = tk.Frame(main_container, bg=self.colors['border'], bd=2)
        display_frame.pack(fill='both', expand=True, pady=5)

        # 스크롤 가능한 텍스트 영역
        self.display = scrolledtext.ScrolledText(
            display_frame,
            font=('Courier New', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg'],
            insertbackground=self.colors['cursor'],
            selectbackground='#003300',
            selectforeground=self.colors['fg'],
            wrap='word',
            relief='flat',
            padx=20,
            pady=15,
            bd=0
        )
        self.display.pack(fill='both', expand=True)
        self.display.config(state='disabled')

        # 디스플레이 클릭 시 입력창에 포커스
        self.display.bind('<Button-1>', lambda e: self.set_focus())

        # 태그 설정
        self.display.tag_config('user', foreground=self.colors['fg'])
        self.display.tag_config('system', foreground=self.colors['system'])
        self.display.tag_config('prompt', foreground=self.colors['prompt'])
        self.display.tag_config('error', foreground='#FF0000')

        # ====== 입력 영역 ======
        input_container = tk.Frame(main_container, bg=self.colors['bg'])
        input_container.pack(fill='x', pady=(10, 0))

        # 입력 프레임 (박스 스타일)
        input_box = tk.Frame(input_container, bg=self.colors['border'], bd=2)
        input_box.pack(fill='x')
        input_inner = tk.Frame(input_box, bg=self.colors['input_bg'])
        input_inner.pack(fill='x', padx=2, pady=2)

        # 프롬프트
        self.prompt_label = tk.Label(
            input_inner,
            text="USER@RPi3 >",
            font=('Courier New', 18, 'bold'),
            bg=self.colors['input_bg'],
            fg=self.colors['prompt'],
            anchor='w'
        )
        self.prompt_label.pack(side='left', padx=10)

        # 입력 필드
        self.input_field = tk.Entry(
            input_inner,
            font=('Courier New', 18, 'bold'),
            bg=self.colors['input_bg'],
            fg=self.colors['fg'],
            insertbackground=self.colors['cursor'],
            relief='flat',
            insertwidth=5,
            bd=0
        )
        self.input_field.pack(side='left', fill='both', expand=True, padx=5, pady=8)
        self.input_field.bind('<Return>', self.send_message)
        self.input_field.bind('<Up>', self.history_up)
        self.input_field.bind('<Down>', self.history_down)

        # 포커스 - 실제 설정은 창이 완전히 뜬 후 after()로 처리
        # (Linux/RPi에서 setup_ui 도중 focus_force는 무시됨)

        # ====== 상태바 ======
        status_frame = tk.Frame(main_container, bg=self.colors['bg'])
        status_frame.pack(fill='x', pady=(10, 0))

        # 상단 구분선
        separator = tk.Label(
            status_frame,
            text="─" * 70,
            font=('Courier New', 10),
            bg=self.colors['bg'],
            fg=self.colors['border']
        )
        separator.pack(fill='x')

        # 상태 정보
        status_info = tk.Frame(status_frame, bg=self.colors['bg'])
        status_info.pack(fill='x')

        self.status_left = tk.Label(
            status_info,
            text="[READY]",
            font=('Courier New', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['system'],
            anchor='w'
        )
        self.status_left.pack(side='left', padx=5)

        self.status_right = tk.Label(
            status_info,
            text=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            font=('Courier New', 11),
            bg=self.colors['bg'],
            fg=self.colors['system'],
            anchor='e'
        )
        self.status_right.pack(side='right', padx=5)

        # 키 힌트
        hint = tk.Label(
            status_frame,
            text="[ESC: Exit] [F11: Toggle Fullscreen] [↑↓: History]",
            font=('Courier New', 9),
            bg=self.colors['bg'],
            fg='#006600',
            anchor='center'
        )
        hint.pack(fill='x')

        # 전체 화면 어디서든 클릭하면 입력창으로 포커스
        main_container.bind('<Button-1>', lambda e: self.set_focus())
        self.root.bind('<Button-1>', lambda e: self.set_focus())

        # 커서 깜빡임 및 시간 업데이트
        self.cursor_blink()
        self.update_clock()
        # 포커스 유지 루프 시작
        self.keep_focus()

    def cursor_blink(self):
        """커서 깜빡임 효과"""
        try:
            current_color = self.input_field.cget('insertbackground')
            new_color = self.colors['cursor'] if current_color == self.colors['bg'] else self.colors['bg']
            self.input_field.config(insertbackground=new_color)
            self.root.after(500, self.cursor_blink)
        except:
            pass

    def update_clock(self):
        """시계 업데이트"""
        try:
            self.status_right.config(text=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            self.root.after(1000, self.update_clock)
        except:
            pass

    def show_boot_sequence(self):
        """부팅 시퀀스 애니메이션"""
        boot_messages = [
            ("system", "[BOOT] Initializing Retro Terminal System..."),
            ("system", "[BOOT] Loading kernel modules..."),
            ("system", "[BOOT] Mounting file systems..."),
            ("system", "[BOOT] Starting network services..."),
            ("system", "[BOOT] Loading ASCII protocols..."),
            ("system", "[BOOT] Establishing connection..."),
            ("prompt", "[OK] All systems operational."),
            ("user", ""),
            ("prompt", "╔═══════════════════════════════════════════════════════════╗"),
            ("prompt", "║                                                           ║"),
            ("prompt", "║          Welcome to RETRO TERMINAL CHAT v1.0             ║"),
            ("prompt", "║                                                           ║"),
            ("prompt", "║  Type 'help' for available commands                      ║"),
            ("prompt", "║  Press ESC to exit | F11 for fullscreen toggle           ║"),
            ("prompt", "║                                                           ║"),
            ("prompt", "╚═══════════════════════════════════════════════════════════╝"),
            ("user", ""),
        ]
        for i, (tag, msg) in enumerate(boot_messages):
            self.root.after(i * 150, lambda t=tag, m=msg: self.add_message(m, t))

        # 부팅 시퀀스 끝나고 포커스 재설정 (충분한 딜레이 확보)
        self.root.after(len(boot_messages) * 150 + 300, self.set_focus)
        self.root.after(len(boot_messages) * 150 + 800, self.set_focus)  # 한 번 더 보장

    def add_message(self, message, tag='user'):
        """메시지 추가"""
        self.display.config(state='normal')
        self.display.insert('end', message + '\n', tag)
        self.display.see('end')
        self.display.config(state='disabled')

    def send_message(self, event=None):
        """메시지 전송"""
        message = self.input_field.get().strip()
        if not message:
            return

        # 히스토리에 추가
        self.message_history.append(message)
        self.history_index = len(self.message_history)

        # 타임스탬프와 함께 사용자 메시지 표시
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.add_message(f"[{timestamp}] USER > {message}", 'user')

        # 입력 필드 클리어
        self.input_field.delete(0, 'end')

        # 명령어 처리
        self.process_command(message)

        # 포커스 유지
        self.set_focus()

        # 상태 업데이트
        self.update_status("Processing...")
        self.root.after(100, lambda: self.update_status("[READY]"))

    def history_up(self, event):
        """히스토리 위로"""
        if self.message_history and self.history_index > 0:
            self.history_index -= 1
            self.input_field.delete(0, 'end')
            self.input_field.insert(0, self.message_history[self.history_index])
        return 'break'

    def history_down(self, event):
        """히스토리 아래로"""
        if self.message_history:
            self.history_index += 1
            self.input_field.delete(0, 'end')
            if self.history_index < len(self.message_history):
                self.input_field.insert(0, self.message_history[self.history_index])
            else:
                self.history_index = len(self.message_history)
        return 'break'

    def process_command(self, command):
        """명령어 처리"""
        cmd = command.lower().strip()

        if cmd == 'help':
            self.show_help()
        elif cmd == 'clear' or cmd == 'cls':
            self.display.config(state='normal')
            self.display.delete('1.0', 'end')
            self.display.config(state='disabled')
            self.add_message("[SYSTEM] Screen cleared.", 'system')
        elif cmd == 'time' or cmd == 'date':
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S %A')
            self.add_message(f"[TIME] {current_time}", 'prompt')
        elif cmd == 'info' or cmd == 'sysinfo':
            self.show_info()
        elif cmd == 'quote':
            self.show_quote()
        elif cmd == 'ascii' or cmd == 'art':
            self.show_ascii_art()
        elif cmd in ['exit', 'quit', 'bye']:
            self.add_message("[SYSTEM] Goodbye! Shutting down...", 'system')
            self.root.after(1000, self.quit_app)
        elif cmd == 'reboot':
            self.add_message("[SYSTEM] Rebooting terminal...", 'system')
            self.root.after(500, self.reboot_terminal)
        elif cmd.startswith('echo '):
            echo_text = command[5:]
            self.add_message(f"[ECHO] {echo_text}", 'prompt')
        else:
            # 기본 에코 응답
            timestamp = datetime.now().strftime('%H:%M:%S')
            response = f"[{timestamp}] SYSTEM > Echo: {command}"
            self.root.after(200, lambda: self.add_message(response, 'system'))

    def show_help(self):
        """도움말 표시"""
        help_text = """╔═══════════════════════════════════════════════════════════╗
║                    AVAILABLE COMMANDS                      ║
╠═══════════════════════════════════════════════════════════╣
║  help         - Display this help message                 ║
║  clear, cls   - Clear the terminal screen                 ║
║  time, date   - Show current date and time                ║
║  info         - Display system information                ║
║  quote        - Show a random retro quote                 ║
║  ascii, art   - Display ASCII art                         ║
║  echo <text>  - Echo back the text                        ║
║  reboot       - Reboot the terminal                       ║
║  exit, quit   - Exit the application                      ║
╠═══════════════════════════════════════════════════════════╣
║  KEYBOARD SHORTCUTS                                        ║
║  ↑ ↓          - Navigate command history                  ║
║  ESC          - Exit application                          ║
║  F11          - Toggle fullscreen mode                    ║
╚═══════════════════════════════════════════════════════════╝"""
        for line in help_text.split('\n'):
            self.add_message(line, 'prompt')

    def show_info(self):
        """시스템 정보 표시"""
        info_text = f"""╔═══════════════════════════════════════════════════════════╗
║                   SYSTEM INFORMATION                       ║
╠═══════════════════════════════════════════════════════════╣
║  Platform     : Raspberry Pi 3                            ║
║  OS           : Raspbian Linux                            ║
║  Terminal     : Retro Terminal v1.0                       ║
║  Python       : {sys.version.split()[0]:<45} ║
║  Resolution   : {self.root.winfo_screenwidth()}x{self.root.winfo_screenheight():<44} ║
║  Status       : OPERATIONAL                               ║
║  Uptime       : Session started                           ║
╚═══════════════════════════════════════════════════════════╝"""
        for line in info_text.split('\n'):
            self.add_message(line, 'system')

    def show_quote(self):
        """랜덤 명언 표시"""
        quotes = [
            ("William Gibson", "The future is already here – it's just not evenly distributed."),
            ("Arthur C. Clarke", "Any sufficiently advanced technology is indistinguishable from magic."),
            ("Terry Pratchett", "In the beginning there was nothing, which exploded."),
            ("Alan Kay", "The best way to predict the future is to invent it."),
            ("Grace Hopper", "The most dangerous phrase in the language is, 'We've always done it this way.'"),
            ("Edsger Dijkstra", "Computer Science is no more about computers than astronomy is about telescopes."),
            ("Donald Knuth", "Premature optimization is the root of all evil."),
            ("Linus Torvalds", "Talk is cheap. Show me the code."),
        ]
        author, quote = random.choice(quotes)
        self.add_message(f'\n"{quote}"', 'prompt')
        self.add_message(f"  - {author}\n", 'prompt')

    def show_ascii_art(self):
        """ASCII 아트 표시"""
        arts = [
"""
    ____  ____  _ _____
   / __ \/ __ \(_)_  /
  / /_/ / /_/ / / / /_
 / _, _/ ____/ /___/ /
/_/ |_/_/   /_//____/
 RETRO TERMINAL CHAT""",
"""
  _____      _             
 |  __ \    | |            
 | |__) |___| |_ _ __ ___  
 |  _  // _ \ __| '__/ _ \ 
 | | \ \  __/ |_| | | (_) |
 |_|  \_\___|\__|_|  \___/ 
   Terminal System v1.0""",
"""
 ___________________
|  _______________  |
| |               | |
| | RETRO  TERM   | |
| | > _           | |
| |_______________| |
|___________________|
    _[_______]_
___[___________]___
|         [_]       |
|___________________|
"""
        ]
        art = random.choice(arts)
        for line in art.split('\n'):
            self.add_message(line, 'prompt')

    def reboot_terminal(self):
        """터미널 재부팅"""
        self.display.config(state='normal')
        self.display.delete('1.0', 'end')
        self.display.config(state='disabled')
        self.message_history.clear()
        self.history_index = 0
        self.show_boot_sequence()

    def update_status(self, status):
        """상태 업데이트"""
        self.status_left.config(text=status)

    def set_focus(self):
        """입력창에 포커스 설정 (Linux/RPi 호환)"""
        try:
            self.root.lift()                      # 창을 최상위로 올림
            self.root.focus_force()               # 루트 창에 먼저 OS 포커스 요청
            self.input_field.focus_set()          # 위젯에 포커스 설정
            self.input_field.focus_force()        # 강제 적용
            self.input_field.icursor('end')       # 커서를 끝으로
        except Exception:
            pass

    def keep_focus(self):
        """포커스 유지 - 1초마다 입력창에 포커스가 있는지 확인"""
        try:
            focused = self.root.focus_get()
            if focused != self.input_field:
                self.input_field.focus_set()
            self.root.after(1000, self.keep_focus)
        except Exception:
            pass

    def toggle_fullscreen(self, event=None):
        """전체화면 토글"""
        current = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not current)
        return 'break'

    def quit_app(self, event=None):
        """애플리케이션 종료"""
        self.root.quit()
        self.root.destroy()


def main():
    # Tkinter 루트 생성
    root = tk.Tk()

    # 화면 렌더링 완료 대기
    root.update_idletasks()

    # 애플리케이션 시작
    app = RetroChatApp(root)

    # 메인루프 시작 직후 포커스 강제 설정 (Linux/RPi 필수)
    root.after(200, app.set_focus)
    root.after(600, app.set_focus)

    # 메인 루프
    root.mainloop()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n[SYSTEM] Shutting down...")
        sys.exit(0)
