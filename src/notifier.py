import os
import subprocess


class Notifier:
    def send(self, code: str, name: str, title: str, message: str):
        line = f"[提醒 {code} {name}] {title}: {message}"
        print(line, flush=True)
        try:
            subprocess.run(
                ["osascript", "-e",
                 f'display notification "{message}" with title "盯盘 {code} {name}" subtitle "{title}"'],
                check=False,
            )
        except Exception as e:
            print(f"[notifier] osascript 失败: {e}")
