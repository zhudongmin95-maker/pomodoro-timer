"""桌面番茄钟 - 专注工作与休息的定时管理工具"""

import tkinter as tk
from tkinter import ttk

IDLE = "idle"
WORKING = "working"
SHORT_BREAK = "short_break"
LONG_BREAK = "long_break"

STATE_TEXT = {
    IDLE: "番茄钟",
    WORKING: "工作中",
    SHORT_BREAK: "短休息",
    LONG_BREAK: "长休息",
}

PHASES = {
    WORKING: {
        "next": None,  # determined by pomodoro_count
        "time_var": "work_min",
        "label": "专注工作中...",
    },
    SHORT_BREAK: {
        "next": WORKING,
        "time_var": "short_break_min",
        "label": "短休息时间!",
    },
    LONG_BREAK: {
        "next": WORKING,
        "time_var": "long_break_min",
        "label": "长休息时间!",
    },
}


class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("番茄钟")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.work_min = tk.IntVar(value=25)
        self.short_break_min = tk.IntVar(value=5)
        self.long_break_min = tk.IntVar(value=15)

        self.state = IDLE
        self.remaining = 0
        self.pomodoro_count = 0
        self.timer_id = None

        self._build_ui()
        self._reset_timer()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=20)
        main.grid(row=0, column=0, sticky="nsew")

        self.status_label = ttk.Label(main, text="准备开始", font=("Microsoft YaHei", 14))
        self.status_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))

        self.time_label = ttk.Label(main, text="25:00", font=("Consolas", 48, "bold"))
        self.time_label.grid(row=1, column=0, columnspan=3, pady=10)

        self.count_label = ttk.Label(main, text="已完成: 0 个番茄钟", font=("Microsoft YaHei", 10))
        self.count_label.grid(row=2, column=0, columnspan=3, pady=(0, 15))

        btn_frame = ttk.Frame(main)
        btn_frame.grid(row=3, column=0, columnspan=3, pady=5)

        self.start_btn = ttk.Button(btn_frame, text="开始", command=self.start, width=8)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.pause_btn = ttk.Button(btn_frame, text="暂停", command=self.pause, width=8, state=tk.DISABLED)
        self.pause_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = ttk.Button(btn_frame, text="重置", command=self.reset, width=8)
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        ttk.Separator(main, orient=tk.HORIZONTAL).grid(
            row=4, column=0, columnspan=3, sticky="ew", pady=15
        )

        settings_frame = ttk.LabelFrame(main, text="设置（分钟）", padding=10)
        settings_frame.grid(row=5, column=0, columnspan=3, sticky="ew")

        for i, (label, var) in enumerate(zip(
            ["工作时长:", "短休息:", "长休息:"],
            [self.work_min, self.short_break_min, self.long_break_min],
        )):
            ttk.Label(settings_frame, text=label).grid(row=i, column=0, sticky="e", padx=(0, 5))
            ttk.Entry(settings_frame, textvariable=var, width=5, justify="center").grid(row=i, column=1, padx=5, pady=2)

        ttk.Button(settings_frame, text="应用", command=self._apply_settings, width=8).grid(
            row=3, column=0, columnspan=2, pady=(10, 0)
        )

    def _cancel_timer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def _set_buttons(self, start_enabled, pause_enabled):
        self.start_btn.config(state=tk.NORMAL if start_enabled else tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL if pause_enabled else tk.DISABLED)

    def _update_display(self):
        minutes = self.remaining // 60
        seconds = self.remaining % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.time_label.config(text=time_str)
        self.root.title(f"{STATE_TEXT[self.state]} - {time_str}" if self.state != IDLE else "番茄钟")

    def _update_count(self):
        self.count_label.config(text=f"已完成: {self.pomodoro_count} 个番茄钟")

    def _apply_settings(self):
        if self.state != IDLE:
            return
        for var in (self.work_min, self.short_break_min, self.long_break_min):
            try:
                val = var.get()
            except tk.TclError:
                var.set(25 if var is self.work_min else 5)
                continue
            if val < 1:
                var.set(25 if var is self.work_min else 1)
        self._reset_timer()

    def _reset_timer(self):
        self.remaining = self.work_min.get() * 60
        self.pomodoro_count = 0
        self.state = IDLE
        self._update_display()
        self._update_count()
        self.status_label.config(text="准备开始")
        self._set_buttons(start_enabled=True, pause_enabled=False)

    def start(self):
        if self.state == IDLE:
            self.state = WORKING
            self.status_label.config(text="专注工作中...")
            self._set_buttons(start_enabled=False, pause_enabled=True)
        self._tick()

    def pause(self):
        self._cancel_timer()
        self._set_buttons(start_enabled=True, pause_enabled=False)
        self.status_label.config(text="已暂停")

    def reset(self):
        self._cancel_timer()
        self._reset_timer()

    def _tick(self):
        if self.remaining > 0:
            self.remaining -= 1
            self._update_display()
            self.timer_id = self.root.after(1000, self._tick)
        else:
            self._next_phase()

    def _next_phase(self):
        self.timer_id = None

        if self.state == WORKING:
            self.pomodoro_count += 1
            self._update_count()
            if self.pomodoro_count % 4 == 0:
                phase = PHASES[LONG_BREAK]
                self.state = LONG_BREAK
            else:
                phase = PHASES[SHORT_BREAK]
                self.state = SHORT_BREAK
            self.remaining = getattr(self, phase["time_var"]).get() * 60
            self.status_label.config(text=phase["label"])
            self._set_buttons(start_enabled=True, pause_enabled=False)
            self._update_display()

        elif self.state in (SHORT_BREAK, LONG_BREAK):
            phase = PHASES[WORKING]
            self.state = WORKING
            self.remaining = getattr(self, phase["time_var"]).get() * 60
            self.status_label.config(text=phase["label"])
            self._tick()

    def _on_close(self):
        self._cancel_timer()
        self.root.destroy()


def main():
    root = tk.Tk()
    PomodoroTimer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
