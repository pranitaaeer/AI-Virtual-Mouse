import math


class GestureController:

    def __init__(self):
        # Per-hand pinch state (hand_index -> bool)
        self._prev_pinch = {}

        # Tunable thresholds
        self.PINCH_RATIO = 0.30        # pinch distance / hand size
        self.MIN_PINCH_PX = 20         # absolute minimum (in pixels)
        self.SCROLL_RATIO = 1.35       # middle tip must be > index tip * this

    def distance(self, p1, p2):
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    def finger_up(self, points, tip, pip):
        return points[tip][1] < points[pip][1]

    def reset_hand(self, hand_index=0):
        """Call when hand disappears to avoid ghost pinches."""
        self._prev_pinch.pop(hand_index, None)

    def reset_all(self):
        self._prev_pinch.clear()

    def detect_gesture(self, points, hand_index=0):
        """
        Returns one of: "scroll", "pinch", "none"
        - "pinch" fires ONCE on pinch start (edge-triggered)
        - "scroll" when index + middle up, ring + pinky folded
        """

        index_up  = self.finger_up(points, 8, 6)
        middle_up = self.finger_up(points, 12, 10)
        ring_up   = self.finger_up(points, 16, 14)
        pinky_up  = self.finger_up(points, 20, 18)

        # ---------------- Scroll gesture ----------------
        # Index + Middle up, Ring + Pinky folded
        scroll_mode = (
            index_up and middle_up
            and not ring_up and not pinky_up
        )

        if scroll_mode:
            self._prev_pinch[hand_index] = False
            return "scroll"

        # ---------------- Pinch gesture ----------------
        pinch_distance = self.distance(points[4], points[8])   # thumb tip - index tip

        hand_size = self.distance(points[0], points[9])        # wrist - middle MCP
        if hand_size < 1:
            hand_size = 1

        threshold = max(self.MIN_PINCH_PX, hand_size * self.PINCH_RATIO)
        pinch_now = pinch_distance < threshold

        prev = self._prev_pinch.get(hand_index, False)

        gesture = "none"
        if pinch_now and not prev:
            gesture = "pinch"      # edge trigger

        self._prev_pinch[hand_index] = pinch_now
        return gesture