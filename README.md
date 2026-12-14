
# AI Virtual Mouse 🖐️🖱️

An AI-powered Virtual Mouse system that allows users to control their computer mouse using real-time hand gestures through a webcam.

The project uses **Python, OpenCV, MediaPipe, and PyAutoGUI** to detect hand landmarks, track finger movements, and perform mouse operations without requiring a physical mouse.

## ✨ Features

- Real-time hand detection using webcam.
- Detection of up to two hands.
- Tracking of 21 hand landmarks per hand.
- Hand skeleton visualization with cyan connections.
- Red indicators on both index fingertips.
- Smooth mouse cursor movement using index finger tracking.
- Left-click using thumb and index finger pinch gesture.
- Double-click using two quick pinch gestures.
- Scroll up and down using a multi-finger gesture.
- Modular and organized Python code structure.

## 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- PyAutoGUI
- NumPy

## 📁 Project Structure

```text
AI-Virtual-Mouse/
│
├── src/
│   ├── __init__.py
│   ├── hand_tracking.py
│   ├── gesture_control.py
│   └── mouse_controller.py
│
├── main.py
├── hand_landmarker.task
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/pranitaaeer/AI-Virtual-Mouse.git
```

### 2. Navigate to the Project Directory

```bash
cd AI-Virtual-Mouse
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Download the MediaPipe Hand Landmark Model

Download the model file from:

https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

Place `hand_landmarker.task` in the project root directory.

### 7. Run the Application

```bash
python main.py
```

## 🖐️ Gesture Controls

| Hand Gesture | Mouse Action |
|---|---|
| Move index finger | Move mouse cursor |
| Thumb + Index finger pinch | Left click |
| Two quick pinch gestures | Double click |
| Index + Middle fingers up, other fingers folded | Scroll up/down |

**Note:** Both hands are detected and their landmarks are visualized. The first detected hand currently controls the actual mouse cursor.

## 🧠 How It Works

1. The webcam captures real-time video frames.
2. MediaPipe detects hands and extracts 21 landmarks for each detected hand.
3. OpenCV draws hand landmarks and skeletal connections.
4. The index fingertip coordinates are mapped to screen coordinates.
5. NumPy interpolation and smoothing help control cursor movement.
6. Gesture recognition identifies pinch and multi-finger scrolling gestures.
7. PyAutoGUI performs mouse movement, clicks, double-clicks, and scrolling.

## 📦 Dependencies

```text
opencv-python
mediapipe==0.10.21
pyautogui
numpy
```

## ⌨️ Controls

- `ESC` – Exit the application.
- Move your hand within the displayed movement area to control the cursor.

## 🔮 Future Improvements

- Independent cursor control using either hand.
- More accurate gesture recognition.
- Adjustable cursor sensitivity.
- Improved gesture stability and performance.
- Additional custom hand gestures.

## 👩‍💻 Author

**Pranita Aeer**

- GitHub: https://github.com/pranitaaeer
- LinkedIn: https://www.linkedin.com/in/pranitaaeer/

---

⭐ If you find this project interesting, feel free to star the repository!
```

**Ek important baat:** README mein jo features likhe hain, unhe GitHub par final push karne se pehle actual application mein test kar lena. Especially click, double-click aur scrolling. Aur `YOUR_USERNAME` ko apne actual GitHub username se replace karna.