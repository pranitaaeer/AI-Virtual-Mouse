import cv2
from collections import deque


class CursorTrail:
    """
    Highlighter-style fading trail behind the cursor.

    Styles:
      - "line"  : thick highlighter stroke (recommended)
      - "fade"  : fading dots
      - "comet" : tapering tail (comet-like)
    """

    def __init__(self, style="line", maxlen=40, max_age=0.6,
                 color=(0, 255, 255), radius=14):
        self.style = style
        self.points = deque(maxlen=maxlen)   # (x, y, timestamp)
        self.max_age = max_age
        self.color = color                   # BGR — yellow highlighter
        self.radius = radius
        self._overlay = None
        self._overlay_shape = None

    # ---------- public API ----------
    def add(self, x, y, now):
        self.points.append((x, y, now))

    def clear(self):
        self.points.clear()

    def draw(self, frame, now):
        """Draw fading trail on `frame` (in place). Returns frame."""
        if not self.points:
            return frame

        h, w = frame.shape[:2]
        if self._overlay_shape != (h, w):
            self._overlay = frame.copy()
            self._overlay_shape = (h, w)
        else:
            self._overlay[:] = frame

        pts = [(p[0], p[1], now - p[2]) for p in self.points]

        drew = False

        # ---------- STYLE 1: FADE DOTS ----------
        if self.style == "fade":
            for x, y, age in pts:
                if age > self.max_age:
                    continue
                f = max(0.0, 1.0 - age / self.max_age)
                r = int(self.radius * (0.35 + 0.65 * f))
                cv2.circle(self._overlay, (x, y), max(1, r),
                           self.color, cv2.FILLED)
                drew = True

        # ---------- STYLE 2: HIGHLIGHTER LINE ----------
        elif self.style == "line":
            for i in range(1, len(pts)):
                x1, y1, a1 = pts[i - 1]
                x2, y2, a2 = pts[i]
                if a1 > self.max_age or a2 > self.max_age:
                    continue
                f = max(0.0, 1.0 - a2 / self.max_age)
                thick = max(1, int(2 + 10 * f))
                cv2.line(self._overlay, (x1, y1), (x2, y2),
                         self.color, thick, cv2.LINE_AA)
                drew = True

        # ---------- STYLE 3: COMET ----------
        elif self.style == "comet":
            n = len(pts)
            for i in range(1, n):
                x1, y1, a1 = pts[i - 1]
                x2, y2, a2 = pts[i]
                if a2 > self.max_age:
                    continue
                f = max(0.0, 1.0 - a2 / self.max_age)
                thick = max(1, int(12 * (i / n) * f))
                cv2.line(self._overlay, (x1, y1), (x2, y2),
                         self.color, thick, cv2.LINE_AA)
                drew = True

        if drew:
            cv2.addWeighted(self._overlay, 0.55, frame, 0.45, 0, frame)

        # drop stale points
        while self.points and (now - self.points[0][2]) > self.max_age:
            self.points.popleft()

        return frame