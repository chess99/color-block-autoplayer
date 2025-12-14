import subprocess
import cv2
import numpy as np
import io
from PIL import Image

def get_screenshot():
    """
    Captures a screenshot from the connected Android device using ADB.
    Returns:
        numpy.ndarray: The screenshot image in BGR format (OpenCV default).
    """
    try:
        # Execute adb command to capture screenshot to stdout
        process = subprocess.Popen(
            ['adb', 'exec-out', 'screencap', '-p'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, stderr = process.communicate()
        
        if process.returncode != 0:
            print(f"Error capturing screenshot: {stderr.decode()}")
            return None
            
        # Convert binary data to numpy array
        image_bytes = np.frombuffer(stdout, np.uint8)
        # Decode image
        image = cv2.imdecode(image_bytes, cv2.IMREAD_COLOR)
        
        return image
    except Exception as e:
        print(f"Exception during screenshot capture: {e}")
        return None

def tap_screen(x, y):
    """
    Simulates a tap on the screen at coordinates (x, y).
    """
    try:
        subprocess.run(['adb', 'shell', 'input', 'tap', str(x), str(y)], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error tapping screen: {e}")

def find_odd_block(image):
    """
    Analyzes the image to find the color block that is different.
    
    Args:
        image (numpy.ndarray): The input image.
        
    Returns:
        tuple: (x, y) coordinates of the center of the odd block, or None if not found.
    """
    if image is None:
        return None

    # Resize for performance (optional, but recommended for high-res screens)
    # Maintain aspect ratio
    h, w = image.shape[:2]
    scale_factor = 1.0
    if w > 1080: # If width is larger than 1080p
        scale_factor = 1080 / w
        new_w = 1080
        new_h = int(h * scale_factor)
        image_proc = cv2.resize(image, (new_w, new_h))
    else:
        image_proc = image.copy()

    # Convert to HSV to separate color information
    hsv = cv2.cvtColor(image_proc, cv2.COLOR_BGR2HSV)
    
    # The background is black. We can threshold to ignore it.
    # We look for saturation or value. Blocks usually have high V.
    # Let's create a mask for non-black pixels.
    # Adjust thresholds based on the game's black background.
    lower_bound = np.array([0, 50, 50]) # Ignore dark/gray/black areas
    upper_bound = np.array([180, 255, 255])
    
    mask = cv2.inRange(hsv, lower_bound, upper_bound)
    
    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    valid_contours = []
    
    # Filter contours
    min_area = 1000 # Minimum area to be considered a block, adjustable
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > min_area:
            # Approximate shape to check if it's roughly square/rectangular
            peri = cv2.arcLength(cnt, True)
            approx = cv2.approxPolyDP(cnt, 0.04 * peri, True)
            if len(approx) >= 4: # Square-ish
                valid_contours.append(cnt)
    
    if len(valid_contours) < 2:
        return None # Need at least 2 blocks to compare

    # Filter by area consistency
    # All blocks in the grid should be roughly the same size
    areas = [cv2.contourArea(c) for c in valid_contours]
    median_area = np.median(areas)
    
    consistent_contours = []
    for i, cnt in enumerate(valid_contours):
        if 0.8 * median_area < areas[i] < 1.2 * median_area:
            consistent_contours.append(cnt)
            
    if len(consistent_contours) < 2:
        return None

    # Collect colors
    block_data = []
    
    for cnt in consistent_contours:
        # Get center
        M = cv2.moments(cnt)
        if M["m00"] != 0:
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
        else:
            continue
            
        # Get average color of the contour
        # Create a mask for this specific contour to sample color accurately
        c_mask = np.zeros(image_proc.shape[:2], dtype="uint8")
        cv2.drawContours(c_mask, [cnt], -1, 255, -1)
        # Erode slightly to avoid border artifacts
        c_mask = cv2.erode(c_mask, None, iterations=2)
        
        mean_color = cv2.mean(image_proc, mask=c_mask)[:3] # BGR
        block_data.append({
            'center': (cX, cY),
            'color': mean_color,
            'contour': cnt
        })
    
    if len(block_data) < 2:
        return None

    # Find the outlier color
    # We can calculate distances between all pairs or just mean distance
    # Since there are N-1 identical colors and 1 different, 
    # the outlier will have a higher distance to the median/mean of others.
    
    colors = np.array([b['color'] for b in block_data])
    
    # Calculate distances
    # A simple way: for each color, calculate sum of distances to all other colors.
    # The one with the largest sum is likely the outlier (because it's far from N-1 items)
    # BUT, if N is large, the N-1 items are close to each other (distance ~0).
    # The outlier is far from N-1 items.
    
    distances = []
    for i in range(len(colors)):
        dist_sum = 0
        for j in range(len(colors)):
            if i == j: continue
            # Euclidean distance in BGR space
            d = np.linalg.norm(colors[i] - colors[j])
            dist_sum += d
        distances.append(dist_sum)
        
    # The one with max distance sum is the outlier
    max_dist_idx = np.argmax(distances)
    
    # Sanity check: if the max distance is very small, it might be noise or all same.
    # But usually in this game, there is a distinct difference.
    # However, as levels progress, difference becomes small.
    
    center_x, center_y = block_data[max_dist_idx]['center']
    # Scale back to original coordinates
    return (int(center_x / scale_factor), int(center_y / scale_factor))

