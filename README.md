# Invisible Cloak: Real-Time Invisibility with OpenCV & NumPy

This project implements a professional, real-time "Invisibility Cloak" (Harry Potter style) using Python, OpenCV, and NumPy. It works by segmenting a configured color (blue by default) from a live video stream and replacing it with a pre-captured background image.

---

## 📂 Project Folder Structure

A standard, clean setup for this project looks like this:

```text
invisible-cloak/
│
├── app.py                # Main Python application source code
├── requirements.txt      # Python dependencies
└── README.md             # This documentation and setup guide
```

---

## ⚡ How the Invisibility Effect Works

The application creates the illusion of invisibility through an elegant, multi-stage image processing pipeline:

```
[Webcam Input] ──> [Flip Frame] ──> [BGR to HSV] ──> [Color Masking (HSV)]
                                                           │
[Clean Mask with Morphology] <─────────────────────────────┘
      │
      ├─> [Inverse Mask] ──> [Apply to Frame] ──────┐
      │                                             ├──> [Combine Regions] ──> [Final Frame]
      └─> [Normal Mask]  ──> [Apply to Background] ─┘
```

### 1. Mirroring & Color Conversion
- **Horizontal Flipping:** Webcam frames are flipped horizontally using `cv2.flip(frame, 1)`. This makes interactions feel natural (like a mirror).
- **BGR to HSV Color Space:** Raw frames are converted from BGR (Blue, Green, Red) to HSV (Hue, Saturation, Value) using `cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)`. 
  - *Why HSV?* In BGR or RGB, color is represented by a mixture of red, green, and blue intensities. This means brightness severely impacts the color values. In HSV, the **Hue (H)** channel represents the pure color color-tone (angle on the color wheel), independent of brightness. This makes color thresholding much more robust under varying ambient lighting conditions.

### 2. Color Thresholding & Mask Creation
- We define a range of target color values (e.g., Hue: `90` to `130` for blue).
- `cv2.inRange()` generates a binary **mask** (a black-and-white image).
  - Pixels falling within the specified HSV boundaries become **white (255)**.
  - All other pixels become **black (0)**.

### 3. Noise Removal with Morphological Operators
Webcam feeds contain sensor noise, and cloth has shadows and wrinkles. To clean up the mask, we perform two morphological operations:
- **Morphological Opening (`cv2.MORPH_OPEN`):** An erosion followed by a dilation. This removes tiny speckles (salt-and-pepper noise) in the background where the color was falsely detected.
- **Dilation (`cv2.dilate`):** Expands the white boundaries. This helps fill in small gaps inside the cloak (like wrinkles or shadow creases) and smooths out the edges of the cloak.

### 4. Image Math & Blending
Once we have a clean mask:
1. **Background Extraction:** We filter the pre-captured background frame, keeping only the pixels where the mask is white (cloak region):
   $$\text{cloak\_region} = \text{background} \times \text{mask}$$
2. **Foreground Extraction:** We invert the mask (`cv2.bitwise_not(mask)`) to select everything *except* the cloak. We filter the current camera frame with this inverted mask:
   $$\text{remaining\_region} = \text{frame} \times \text{mask\_inverse}$$
3. **Merging:** We combine the two images:
   $$\text{output\_frame} = \text{cloak\_region} + \text{remaining\_region}$$
   This fills the cloak region with the pre-captured background while keeping the rest of the frame untouched!

---

## 🛠️ Step-by-Step Installation Instructions

### Prerequisites
Ensure you have Python 3.7+ installed on your computer. You can check your version by running:
```bash
python --version
```

### Step 1: Clone or Create the Project Directory
Create a folder for the project on your machine:
```bash
mkdir invisible-cloak
cd invisible-cloak
```

### Step 2: Create a Virtual Environment (Recommended)
Creating a virtual environment prevents package conflicts with other projects:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
Install the required packages using the `requirements.txt` file:
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
Launch the app with:
```bash
python app.py
```

---

## 💡 Troubleshooting Tips

### 1. The background is showing pieces of me!
- **Root Cause:** You were in the frame during the first 60 frames, or the camera was shaking.
- **Solution:** Make sure you are completely out of the camera's view when you start the program. Stay out for at least 2-3 seconds until the window titled "INVISIBLE CLOAK" shows your room background without you.

### 2. The cloak isn't fully invisible, or has "holes" (flickering black spots)
- **Root Cause:** Insufficient saturation/brightness thresholding, or the room has heavy shadows.
- **Solution:** 
  - Ensure your room is well and evenly lit. Avoid strong shadows.
  - Bring down `SAT_MIN` or `VAL_MIN` (e.g., to `40`) in `app.py` to make the detector more forgiving in dim lighting.
  - Increase the number of Morphological Dilation iterations to fill in larger holes.

### 3. Part of my room (walls, chairs, eyes) is also turning invisible!
- **Root Cause:** Other objects in your room are similar in color to your cloak.
- **Solution:**
  - Remove items matching your cloak's color from the camera's field of view.
  - Narrow down the HSV boundaries (e.g., reduce the Hue span, or raise `SAT_MIN` so only very vibrant parts of the cloth trigger the effect).

---

## 🚀 Suggestions for Future Improvements

### 1. Multiple Cloak Colors
Modify the script to support several colors. You can declare multiple ranges and combine masks using bitwise OR:
```python
mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)
mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
combined_mask = mask_blue | mask_red1 | mask_red2
```

### 2. GUI Controls for HSV Adjustment
Instead of hardcoding HSV values, build OpenCV Trackbars to dynamically adjust thresholds in real-time:
```python
def nothing(x): pass
cv2.namedWindow("Tuning")
cv2.createTrackbar("L-H", "Tuning", 90, 180, nothing)
# Use cv2.getTrackbarPos("L-H", "Tuning") inside your main loop!
```

### 3. Background Recalibration Key
Allow the user to recapture the background at any time by pressing a key (e.g., `'r'`):
```python
if key == ord('r'):
    print("Recalibrating...")
    # Capture a new frame as background
```

### 4. Output Video Recording
Record your invisibility tricks to a video file using OpenCV's `VideoWriter`:
```python
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter('invisibility_trick.avi', fourcc, 20.0, (640, 480))
# inside loop: out.write(output_frame)
# on exit: out.release()
```

### 5. AI-Based Object Segmentation (Semantic Invisibility)
Instead of thresholding by color, use pre-trained deep learning models (like **MediaPipe Self-Segmentation** or **YOLOv8-segmentation**) to detect a person's body or specific garments and replace them with the background. This lets you turn invisible *regardless of the color you are wearing!*
