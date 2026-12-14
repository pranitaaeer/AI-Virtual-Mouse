import cv2
import mediapipe as mp
import time


class HandTracker:

    def __init__(self, model_path="hand_landmarker.task"):
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.6,
            min_tracking_confidence=0.6,
        )
        self.landmarker = HandLandmarker.create_from_options(options)

        self.connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17),
        ]

        self.CYAN  = (255, 255, 0)
        self.RED   = (0, 0, 255)
        self.WHITE = (255, 255, 255)

    def detect_hands(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp = int(time.monotonic() * 1000)
        result = self.landmarker.detect_for_video(mp_image, timestamp)

        all_hands = []
        if result.hand_landmarks:
            h, w, _ = frame.shape
            for hand in result.hand_landmarks:
                points = [(int(lm.x * w), int(lm.y * h)) for lm in hand]
                all_hands.append(points)
        return all_hands

    def draw_hands(self, frame, all_hands, control_index=0):
        """
        Draw ALL hands. Red dot on BOTH index tips.
        The *control* hand gets a slightly bigger / outlined red dot.
        """
        for hand_index, points in enumerate(all_hands):
            # cyan connections
            for start, end in self.connections:
                cv2.line(frame, points[start], points[end], self.CYAN, 3)

            # white landmarks
            for x, y in points:
                cv2.circle(frame, (x, y), 5, self.WHITE, cv2.FILLED)

            # ---- RED dot on index fingertip for EVERY hand ----
            ix, iy = points[8]
            cv2.circle(frame, (ix, iy), 12, self.RED, cv2.FILLED)

            # Control hand gets a ring marker so user knows which one drives the mouse
            if hand_index == control_index:
                cv2.circle(frame, (ix, iy), 18, self.RED, 2)
                label = f"Hand {hand_index + 1} (CONTROL)"
            else:
                label = f"Hand {hand_index + 1}"

            cv2.putText(
                frame, label,
                (points[0][0] + 15, points[0][1]),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.CYAN, 2,
            )
        return frame

    def close(self):
        self.landmarker.close()