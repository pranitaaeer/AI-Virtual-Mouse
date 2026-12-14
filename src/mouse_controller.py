import pyautogui
import numpy as np
import time


class MouseController:

    def __init__(self, screen_width, screen_height):
        self.screen_width  = screen_width
        self.screen_height = screen_height

        self.margin = 100
        self.smoothening = 5

        self.prev_x, self.prev_y = pyautogui.position()

        # Click / double-click state
        self.pending_click = False
        self.click_time = 0
        self.click_position = (0, 0)
        self.double_click_interval = 0.35

        # Scroll state
        self.previous_scroll_y = None
        self.scroll_threshold = 12
        self.scroll_cooldown = 0.04
        self._last_scroll_time = 0

        # Hard safety: don't touch real mouse too fast
        pyautogui.PAUSE = 0

    # ---------- cursor movement ----------
    def move_cursor(self, index_x, index_y, frame_width, frame_height):
        target_x = np.interp(
            index_x,
            [self.margin, frame_width - self.margin],
            [0, self.screen_width - 1],
        )
        target_y = np.interp(
            index_y,
            [self.margin, frame_height - self.margin],
            [0, self.screen_height - 1],
        )

        curr_x = self.prev_x + (target_x - self.prev_x) / self.smoothening
        curr_y = self.prev_y + (target_y - self.prev_y) / self.smoothening

        try:
            pyautogui.moveTo(int(curr_x), int(curr_y), _pause=False)
        except pyautogui.FailSafeException:
            raise

        self.prev_x, self.prev_y = curr_x, curr_y

    # ---------- clicks ----------
    def handle_click(self, gesture):
        now = time.monotonic()

        # Resolve pending single click after interval
        if self.pending_click and now - self.click_time > self.double_click_interval:
            try:
                pyautogui.click(x=self.click_position[0], y=self.click_position[1])
            except pyautogui.FailSafeException:
                raise
            self.pending_click = False

        if gesture == "pinch":
            pos = pyautogui.position()

            if (self.pending_click
                    and now - self.click_time <= self.double_click_interval):
                try:
                    pyautogui.doubleClick(x=pos.x, y=pos.y, interval=0.12)
                except pyautogui.FailSafeException:
                    raise
                self.pending_click = False
            else:
                self.pending_click = True
                self.click_time = now
                self.click_position = (pos.x, pos.y)

    # ---------- scroll ----------
    def handle_scroll(self, points):
        now = time.monotonic()
        if now - self._last_scroll_time < self.scroll_cooldown:
            return

        current_y = (points[8][1] + points[12][1]) // 2

        if self.previous_scroll_y is not None:
            movement = self.previous_scroll_y - current_y
            if abs(movement) >= self.scroll_threshold:
                try:
                    pyautogui.scroll(1 if movement > 0 else -1)
                except pyautogui.FailSafeException:
                    raise
                self.previous_scroll_y = current_y
                self._last_scroll_time = now
        else:
            self.previous_scroll_y = current_y

    def reset_scroll(self):
        self.previous_scroll_y = None