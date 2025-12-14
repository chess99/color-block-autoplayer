import time
import sys
import utils

def run_game_loop():
    print("Game loop started. Press Ctrl+C to stop manually.")
    consecutive_failures = 0
    max_failures = 5 # Allow some frames of transition
    
    try:
        while True:
            start_time = time.time()
            
            # 1. Capture
            image = utils.get_screenshot()
            if image is None:
                print("Failed to capture screenshot.")
                consecutive_failures += 1
            else:
                # 2. Analyze
                target = utils.find_odd_block(image)
                
                if target:
                    print(f"Found target at {target}. Tapping...")
                    utils.tap_screen(target[0], target[1])
                    consecutive_failures = 0 # Reset counter
                    
                    # Wait for animation/next level. 
                    # Fast levels might need less wait, but we need to wait for screen update.
                    # Capture takes time (~100-500ms via exec-out), so implicit wait exists.
                    # Add a small sleep to be safe.
                    time.sleep(0.1) 
                else:
                    print("No target found. (Transition or Game Over?)")
                    consecutive_failures += 1
            
            if consecutive_failures >= max_failures:
                print("Consecutive failures reached limit. Assuming Game Over or not in game.")
                break
                
            # Optional: Limit FPS if screenshot is too fast
            # elapsed = time.time() - start_time
            # if elapsed < 0.5:
            #    time.sleep(0.5 - elapsed)
                
    except KeyboardInterrupt:
        print("\nManual stop triggered.")
    except Exception as e:
        print(f"An error occurred: {e}")

def main():
    print("=== Color Block Game Auto-Player ===")
    print("Requirements: Android device connected via ADB and game open.")
    print("1. Connect device.")
    print("2. Open the game to the start level.")
    
    while True:
        print("\nOptions:")
        print("[s] Start Auto-Player")
        print("[q] Quit")
        
        choice = input("Enter choice: ").strip().lower()
        
        if choice == 's':
            run_game_loop()
        elif choice == 'q':
            print("Exiting...")
            sys.exit(0)
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()

