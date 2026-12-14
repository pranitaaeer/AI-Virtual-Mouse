import cv2
import pyautogui
import time
import platform

from src.cursor_trail import CursorTrail
from src.hand_tracking import HandTracker
from src.gesture_control import GestureController
from src.mouse_controller import MouseController

# =====================================
# 1. SCREEN CONFIGURATION
# =====================================
screen_width, screen_height = pyautogui.size()
pyautogui.FAILSAFE = True      # move mouse to top-left corner to panic-stop

# =====================================
# 2. INITIALIZE MODULES
# =====================================
tracker = HandTracker(model_path="hand_landmarker.task")
gesture_controller = GestureController()
mouse_controller = MouseController(screen_width, screen_height)

# =====================================
# 2b. CURSOR TRAIL (highlighter effect)
# =====================================
trail = CursorTrail(
    style="line",          # try "fade" | "line" | "comet"
    maxlen=40,
    max_age=0.6,
    color=(0, 255, 255),   # yellow highlighter (BGR)
    radius=14,
)

# =====================================
# 2c. HELPER — glowing cursor marker
# =====================================
def draw_cursor_marker(frame, x, y):
    # outer glow ring
    cv2.circle(frame, (x, y), 22, (0, 180, 255), 2)
    # inner filled dot
    cv2.circle(frame, (x, y), 10, (0, 255, 255), cv2.FILLED)
    # thin crosshair
    cv2.line(frame, (x - 18, y), (x + 18, y), (0, 255, 255), 1)
    cv2.line(frame, (x, y - 18), (x, y + 18), (0, 255, 255), 1)
    return frame

# =====================================
# 3. WEBCAM SETUP (CAP_DSHOW only on Windows)
# =====================================
if platform.system() == "Windows":
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
else:
    cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)   # reduces webcam freeze / lag

if not cap.isOpened():
    print("Cannot open webcam")
    tracker.close()
    raise SystemExit(1)

window_name = "AI Virtual Mouse"
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
cv2.resizeWindow(window_name, 1200, 800)

# =====================================
# 4. MAIN LOOP
# =====================================
try:
    while True:
        success, frame = cap.read()
        if not success:
            print("Cannot read webcam frame — retrying...")
            continue

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        now = time.monotonic()

        all_hands = tracker.detect_hands(frame)

        # Draw ALL hands (red dot on every index tip) — control_index=0
        frame = tracker.draw_hands(frame, all_hands, control_index=0)

        # ---------- MOUSE CONTROL ----------
        if all_hands:
            control_hand = all_hands[0]
            index_x, index_y = control_hand[8]

            gesture = gesture_controller.detect_gesture(control_hand, hand_index=0)

            if gesture != "scroll":
                # ✅ add trail sample + draw glowing cursor marker
                trail.add(index_x, index_y, now)
                frame = draw_cursor_marker(frame, index_x, index_y)

                mouse_controller.move_cursor(index_x, index_y, w, h)
                mouse_controller.reset_scroll()
            else:
                mouse_controller.handle_scroll(control_hand)
                cv2.putText(frame, "SCROLL MODE", (20, 120),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            mouse_controller.handle_click("pinch" if gesture == "pinch" else "none")

            cv2.putText(frame, "MOUSE: ACTIVE", (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            trail.clear()                  # no hand → clear trail
            gesture_controller.reset_all()
            mouse_controller.reset_scroll()
            cv2.putText(frame, "SHOW YOUR HANDS", (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # ✅ Draw fading highlighter trail (on top of hand skeleton)
        frame = trail.draw(frame, now)

        # ---------- DISPLAY INFO ----------
        cv2.putText(frame, f"Hands Detected: {len(all_hands)}",
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.rectangle(frame, (100, 100), (w - 100, h - 100), (255, 255, 0), 2)

        cv2.putText(frame, "CYAN: Hand Lines | RED: Index Tips (both hands)",
                    (20, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "ESC: Exit | Move mouse to top-left = Panic stop",
                    (20, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        cv2.imshow(window_name, frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    cap.release()
    tracker.close()
    cv2.destroyAllWindows()
    print("AI Virtual Mouse stopped!")