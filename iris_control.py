import cv2
import mediapipe as mp
from pynput.mouse import Controller, Button
import pyautogui
import time
def start():
# -------------------- CONFIG --------------------
    mp_face_mesh = mp.solutions.face_mesh
    LEFT_IRIS = [474, 475, 476, 477]
    RIGHT_IRIS = [469, 470, 471, 472]

    # Proper eye landmarks for accurate closure detection
    LEFT_EYE = [362, 385, 387, 263, 373, 380]  # More comprehensive eye landmarks
    RIGHT_EYE = [33, 160, 158, 133, 153, 144]  # More comprehensive eye landmarks

    BLINK_THRESHOLD = 0.25  # eye aspect ratio threshold for closure (adjusted for new calculation)
    BLINK_FRAMES = 3        # frames for wink detection (more frames to avoid false positives)
    LONG_CLOSE_SECONDS = 8  # seconds for intentional exit (longer to avoid accidental exit)
    DEBOUNCE_BLINK = 0.8    # seconds to ignore short blinks (longer debounce)
    MIN_BLINK_INTERVAL = 0.1  # minimum time between blinks to be considered intentional

    cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
    mouse = Controller()
    screen_width, screen_height = pyautogui.size()

    # -------------------- HELPER FUNCTION --------------------
    def eye_aspect_ratio(eye_landmarks):
        """
        Calculate the Eye Aspect Ratio (EAR) using the formula:
        EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)
        This is a more accurate measure of eye closure.
        """
        # Extract the 6 eye landmarks
        p1, p2, p3, p4, p5, p6 = eye_landmarks
        
        # Calculate vertical distances
        A = abs(p2.y - p6.y)
        B = abs(p3.y - p5.y)
        
        # Calculate horizontal distance
        C = abs(p1.x - p4.x)
        
        # Avoid division by zero
        if C < 0.001:
            return 0.0
        
        # Calculate EAR
        ear = (A + B) / (2.0 * C)
        return ear

    # -------------------- CALIBRATION --------------------
    print("Calibration: look at each screen point when prompted.")
    calibration_points = [
        "top-left", "top-center", "top-right",
        "center-left", "center", "center-right",
        "bottom-left", "bottom-center", "bottom-right"
    ]
    iris_positions = []

    with mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True,
                            min_detection_confidence=0.5, min_tracking_confidence=0.5) as face_mesh:
        for point in calibration_points:
            input(f"Press Enter and look at {point}...")
            centers = []
            for _ in range(20):
                ret, frame = cap.read()
                if not ret:
                    continue
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = face_mesh.process(rgb)
                if results.multi_face_landmarks:
                    lm = results.multi_face_landmarks[0]
                    left_x = sum([lm.landmark[i].x for i in LEFT_IRIS]) / 4
                    left_y = sum([lm.landmark[i].y for i in LEFT_IRIS]) / 4
                    right_x = sum([lm.landmark[i].x for i in RIGHT_IRIS]) / 4
                    right_y = sum([lm.landmark[i].y for i in RIGHT_IRIS]) / 4
                    centers.append(((left_x + right_x)/2, (left_y + right_y)/2))
                time.sleep(0.05)
            avg_x = sum([c[0] for c in centers])/len(centers)
            avg_y = sum([c[1] for c in centers])/len(centers)
            iris_positions.append((avg_x, avg_y))

    min_x = min([p[0] for p in iris_positions])
    max_x = max([p[0] for p in iris_positions])
    min_y = min([p[1] for p in iris_positions])
    max_y = max([p[1] for p in iris_positions])
    print("Calibration done!")

    # -------------------- REAL-TIME TRACKING --------------------
    prev_screen_x, prev_screen_y = 0, 0
    wink_counter_left = 0
    wink_counter_right = 0
    click_ready_left = True
    click_ready_right = True
    both_closed_start = None
    last_blink_time = 0
    consecutive_closed_frames = 0
    exit_sequence_start = None
    exit_sequence_frames = 0

    with mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True,
                            min_detection_confidence=0.5, min_tracking_confidence=0.5) as face_mesh:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb)

            if results.multi_face_landmarks:
                lm = results.multi_face_landmarks[0]
                h, w, _ = frame.shape

                # ---------------- IRIS TRACKING ----------------
                left_x = sum([lm.landmark[i].x for i in LEFT_IRIS]) / 4
                left_y = sum([lm.landmark[i].y for i in LEFT_IRIS]) / 4
                right_x = sum([lm.landmark[i].x for i in RIGHT_IRIS]) / 4
                right_y = sum([lm.landmark[i].y for i in RIGHT_IRIS]) / 4
                iris_x = (left_x + right_x) / 2
                iris_y = (left_y + right_y) / 2

                # map to calibrated screen range
                norm_x = (iris_x - min_x) / (max_x - min_x)
                norm_y = (iris_y - min_y) / (max_y - min_y)
                norm_x = max(0, min(1, norm_x))
                norm_y = max(0, min(1, norm_y))

                screen_x = int(norm_x * screen_width)
                screen_y = int(norm_y * screen_height)

                # smoothing
                smooth_x = int(prev_screen_x * 0.8 + screen_x * 0.2)
                smooth_y = int(prev_screen_y * 0.8 + screen_y * 0.2)
                prev_screen_x, prev_screen_y = smooth_x, smooth_y

                mouse.position = (smooth_x, smooth_y)

                # ---------------- WINK / CLICK ----------------
                # Extract eye landmarks for EAR calculation
                left_eye_landmarks = [lm.landmark[i] for i in LEFT_EYE]
                right_eye_landmarks = [lm.landmark[i] for i in RIGHT_EYE]
                
                left_ear = eye_aspect_ratio(left_eye_landmarks)
                right_ear = eye_aspect_ratio(right_eye_landmarks)

                left_closed = left_ear < BLINK_THRESHOLD
                right_closed = right_ear < BLINK_THRESHOLD
                both_closed = left_closed and right_closed

                # Track consecutive frames with both eyes closed
                if both_closed:
                    consecutive_closed_frames += 1
                    # Only start exit sequence after we have stable detection (at least 5 consecutive frames)
                    if exit_sequence_start is None and consecutive_closed_frames >= 5:
                        exit_sequence_start = time.time()
                        exit_sequence_frames = 0
                    if exit_sequence_start is not None:
                        exit_sequence_frames += 1
                else:
                    # Eyes are open - reset exit sequence completely
                    consecutive_closed_frames = 0
                    exit_sequence_start = None
                    exit_sequence_frames = 0

                # Check for intentional exit (eyes closed for LONG_CLOSE_SECONDS with minimal blinking)
                if (exit_sequence_start and 
                    time.time() - exit_sequence_start >= LONG_CLOSE_SECONDS and
                    consecutive_closed_frames >= 30):  # At least 30 frames (1 second at 30fps)
                    print("Both eyes intentionally closed for 8 seconds. Exiting...")
                    break

                # left wink detection (with improved debouncing)
                if left_closed and not right_closed:
                    current_time = time.time()
                    if current_time - last_blink_time > MIN_BLINK_INTERVAL:
                        wink_counter_left += 1
                else:
                    if wink_counter_left >= BLINK_FRAMES and click_ready_left:
                        mouse.click(Button.left)
                        click_ready_left = False
                        last_blink_time = time.time()
                    wink_counter_left = 0
                    click_ready_left = True

                # right wink detection (with improved debouncing)
                if right_closed and not left_closed:
                    current_time = time.time()
                    if current_time - last_blink_time > MIN_BLINK_INTERVAL:
                        wink_counter_right += 1
                else:
                    if wink_counter_right >= BLINK_FRAMES and click_ready_right:
                        mouse.click(Button.right)
                        click_ready_right = False
                        last_blink_time = time.time()
                    wink_counter_right = 0
                    click_ready_right = True

                # ---------------- DRAW IRIS ----------------
                cv2.circle(frame, (int(left_x * w), int(left_y * h)), 3, (0, 255, 0), -1)
                cv2.circle(frame, (int(right_x * w), int(right_y * h)), 3, (0, 255, 0), -1)

                # Draw eye closure status
                left_color = (0, 0, 255) if left_closed else (0, 255, 0)
                right_color = (0, 0, 255) if right_closed else (0, 255, 0)
                
                # Draw rectangles around eyes to show closure status
                # Use the outer eye landmarks for more accurate rectangles
                left_eye_outer = [
                    int(lm.landmark[LEFT_EYE[0]].x * w),  # Leftmost point
                    int(lm.landmark[LEFT_EYE[1]].y * h),  # Topmost point
                    int(lm.landmark[LEFT_EYE[2]].x * w),  # Rightmost point
                    int(lm.landmark[LEFT_EYE[3]].y * h)   # Bottommost point
                ]
                
                right_eye_outer = [
                    int(lm.landmark[RIGHT_EYE[0]].x * w),  # Leftmost point
                    int(lm.landmark[RIGHT_EYE[1]].y * h),  # Topmost point
                    int(lm.landmark[RIGHT_EYE[2]].x * w),  # Rightmost point
                    int(lm.landmark[RIGHT_EYE[3]].y * h)   # Bottommost point
                ]
                
                # Draw smaller, more accurate rectangles
                cv2.rectangle(frame, 
                            (left_eye_outer[0] - 5, left_eye_outer[1] - 5), 
                            (left_eye_outer[2] + 5, left_eye_outer[3] + 5), 
                            left_color, 2)
                cv2.rectangle(frame, 
                            (right_eye_outer[0] - 5, right_eye_outer[1] - 5), 
                            (right_eye_outer[2] + 5, right_eye_outer[3] + 5), 
                            right_color, 2)

                # Show exit countdown if eyes are closed
                if exit_sequence_start:
                    remaining_time = max(0, LONG_CLOSE_SECONDS - (time.time() - exit_sequence_start))
                    countdown_text = f"Exit in: {remaining_time:.1f}s"
                    cv2.putText(frame, countdown_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    
                    # Show progress bar
                    progress = 1 - (remaining_time / LONG_CLOSE_SECONDS)
                    bar_width = 200
                    bar_height = 20
                    cv2.rectangle(frame, (10, 50), (10 + int(bar_width * progress), 50 + bar_height), (0, 255, 0), -1)
                    cv2.rectangle(frame, (10, 50), (10 + bar_width, 50 + bar_height), (255, 255, 255), 2)
                elif consecutive_closed_frames > 0:
                    # Show that we're counting frames but exit sequence hasn't started yet
                    status_text = f"Eyes Closed - Counting: {consecutive_closed_frames}/5"
                    cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 165, 0), 2)  # Orange color
                    
                    # Show instructions
                    instruction_text = "Keep eyes closed to start exit sequence"
                    cv2.putText(frame, instruction_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                else:
                    # Show normal status
                    status_text = "Eyes Open - Normal Operation"
                    cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    # Show instructions
                    instruction_text = "Close both eyes for 8 seconds to exit"
                    cv2.putText(frame, instruction_text, (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    
                    # Show debug info
                    debug_text1 = f"Left EAR: {left_ear:.3f} (closed: {left_closed})"
                    debug_text2 = f"Right EAR: {right_ear:.3f} (closed: {right_closed})"
                    debug_text3 = f"Consecutive closed: {consecutive_closed_frames}"
                    cv2.putText(frame, debug_text1, (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                    cv2.putText(frame, debug_text2, (10, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                    cv2.putText(frame, debug_text3, (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                    
                    # Show threshold information
                    threshold_text = f"Threshold: {BLINK_THRESHOLD:.3f} (Lower = Closed)"
                    cv2.putText(frame, threshold_text, (10, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                    
                    # Show exit sequence status
                    if exit_sequence_start:
                        debug_text4 = f"Exit sequence: ACTIVE ({exit_sequence_frames} frames)"
                        cv2.putText(frame, debug_text4, (10, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
                    else:
                        debug_text4 = f"Exit sequence: INACTIVE"
                        cv2.putText(frame, debug_text4, (10, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (128, 128, 128), 1)

            cv2.imshow("Iris Tracker", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    