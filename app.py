"""
Invisible Cloak - Harry Potter Style Invisibility Effect
========================================================
Author: AI Assistant
License: Apache-2.0

This application uses OpenCV and NumPy to detect a specific color of cloth 
(blue by default) in a real-time webcam stream and replace it with a 
previously captured static background, creating an "Invisibility Cloak" effect.

Requirements:
- Python 3.x
- opencv-python (cv2)
- numpy

Usage:
1. Run the script: python app.py
2. Make sure you are NOT in the camera frame for the first 2-3 seconds while 
   it calibrates and captures the background.
3. Bring a blue cloth (or the color you configured) into the frame to see the magic.
4. Press ESC to exit the application.
"""

import cv2
import numpy as np
import time

# ==========================================
# CONFIGURATION: Color Detection Range (HSV)
# ==========================================
# Default color is BLUE.
# To detect other colors, modify these ranges.
# Tip: Use the interactive web application to find the perfect HSV ranges for your cloth!

# Blue Range
HUE_MIN = 90
HUE_MAX = 130
SAT_MIN = 50
SAT_MAX = 255
VAL_MIN = 50
VAL_MAX = 255

# Alternative ranges (uncomment to use):
# RED Range (Note: Red wraps around Hue 180, which requires combining two masks)
# HUE_MIN1, HUE_MAX1 = 0, 10
# HUE_MIN2, HUE_MAX2 = 170, 180

# GREEN Range
# HUE_MIN, HUE_MAX = 35, 85
# SAT_MIN, SAT_MAX = 50, 255
# VAL_MIN, VAL_MAX = 50, 255


def main():
    # 1. Initialize Webcam
    # Camera index 0 is typically the built-in webcam.
    print("[INFO] Initializing webcam...")
    cap = cv2.VideoCapture(0)

    # Check if webcam was opened successfully
    if not cap.isOpened():
        print("[ERROR] Could not access the webcam (Index 0).")
        print("[ERROR] Please ensure no other application is using the camera and that permissions are granted.")
        return

    # Let the camera warm up for a moment
    time.sleep(1)

    background = None
    num_calibration_frames = 60
    print(f"[INFO] Starting background capture ({num_calibration_frames} frames). Please stay out of the frame!")

    # 2. Capture the background
    for i in range(num_calibration_frames):
        ret, frame = cap.read()
        if not ret:
            print("[WARNING] Failed to grab frame during background capture. Retrying...")
            continue
        
        # Mirror the frame horizontally so it feels natural (like a mirror)
        frame = cv2.flip(frame, 1)
        
        # Convert to float for averaging to get a noise-free background
        if background is None:
            background = frame.astype(np.float32)
        else:
            # Running average to get a clean, denoised background frame
            background = cv2.accumulateWeighted(frame, background, 0.1)

        # Show calibration progress on screen
        display_frame = frame.copy()
        text = f"Capturing Background: {i + 1}/{num_calibration_frames}"
        cv2.putText(display_frame, text, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
        cv2.putText(display_frame, "Please stay OUT of the frame!", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.imshow("INVISIBLE CLOAK", display_frame)
        
        # Exit if ESC is pressed during calibration
        if cv2.waitKey(1) & 0xFF == 27:
            print("[INFO] Calibration cancelled by user.")
            cap.release()
            cv2.destroyAllWindows()
            return

    # Convert background back to 8-bit unsigned integer
    background = background.astype(np.uint8)
    print("[INFO] Background captured successfully! Bring in the invisible cloak.")

    # Initialize variables for FPS calculation
    prev_time = 0
    curr_time = 0

    # 3. Main Real-time Processing Loop
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to grab frame.")
            break

        # Mirror the frame horizontally
        frame = cv2.flip(frame, 1)

        # Convert the frame from BGR to HSV color space
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Define HSV range boundaries for the cloak color
        lower_bound = np.array([HUE_MIN, SAT_MIN, VAL_MIN])
        upper_bound = np.array([HUE_MAX, SAT_MAX, VAL_MAX])

        # Create a binary mask to segment the cloak color
        # 255 (white) for matching pixels, 0 (black) for others
        mask = cv2.inRange(hsv, lower_bound, upper_bound)

        # 4. Morphological Transformations to Clean the Mask
        # - Opening: Erosion followed by Dilation. This removes tiny speckles/noise in the background.
        # - Dilation: Expands the mask slightly to cover edges smoothly and fill in black gaps.
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
        mask = cv2.dilate(mask, kernel, iterations=1)

        # Create the inverse mask (foreground mask)
        # This represents all regions of the frame EXCEPT the cloak
        mask_inverse = cv2.bitwise_not(mask)

        # 5. Segment and Combine Background and Foreground
        # - Segment the Cloak Region: Keep background pixels only where the cloak mask is active
        cloak_region = cv2.bitwise_and(background, background, mask=mask)

        # - Segment the Remaining Scene: Keep the original frame pixels where the cloak mask is NOT active
        remaining_region = cv2.bitwise_and(frame, frame, mask=mask_inverse)

        # - Merge the two regions to create the invisibility effect
        output_frame = cv2.addWeighted(cloak_region, 1, remaining_region, 1, 0)

        # 6. Calculate and Display FPS (Frames Per Second)
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
        prev_time = curr_time

        # Draw UI overlay and instructions on the output frame
        # FPS display
        cv2.putText(output_frame, f"FPS: {int(fps)}", (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Overlay visual separator and instructions
        cv2.putText(output_frame, "INSTRUCTIONS:", (15, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(output_frame, "- Wear a blue cloth", (15, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 215, 255), 1, cv2.LINE_AA)
        cv2.putText(output_frame, "- Press ESC to exit", (15, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)

        # Add a subtle glowing visual dot to indicate active processing
        dot_color = (0, 0, 255) if int(time.time() * 2) % 2 == 0 else (0, 255, 0)
        cv2.circle(output_frame, (output_frame.shape[1] - 25, 25), 8, dot_color, -1)
        cv2.putText(output_frame, "REC", (output_frame.shape[1] - 70, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        # 7. Render Final Output
        cv2.imshow("INVISIBLE CLOAK", output_frame)

        # 8. Keyboard Controls
        # Press ESC (ASCII 27) to break the loop and exit
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            print("[INFO] Exiting application...")
            break

    # 9. Clean up resources
    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] App closed successfully.")


if __name__ == "__main__":
    main()
