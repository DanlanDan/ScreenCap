import subprocess
import cv2
import numpy as np

class ScreenMirror:
    def __init__(self):
        # We use a pipe to read the output of the adb command directly
        self.adb_command = ['adb', 'exec-out', 'screencap', '-p']

    def check_connection(self):
        """Checks if a device is connected via ADB."""
        try:
            result = subprocess.run(['adb', 'devices'], capture_output=True, text=True)
            if 'device' in result.stdout and 'List of devices attached' in result.stdout:
                print("Device connected successfully.")
                return True
            else:
                print("No device found. Please connect your phone and enable USB Debugging.")
                return False
        except FileNotFoundError:
            print("ADB not found. Please ensure Android Platform Tools are installed and in your PATH.")
            return False

    def start_stream(self):
        """Captures screen and displays it."""
        if not self.check_connection():
            return

        print("Starting screen mirror... Press 'q' to quit.")
        
        while True:
            # 1. execute the adb screencap command
            # This runs 'adb exec-out screencap -p' which returns a PNG image stream
            pipe = subprocess.Popen(self.adb_command, stdout=subprocess.PIPE)
            
            # 2. Read the binary data from stdout
            image_bytes = pipe.stdout.read() # type: ignore
            
            # 3. If we received data, process it
            if image_bytes:
                # Convert bytes to numpy array
                # distinct step for image processing
                image_buffer = np.frombuffer(image_bytes, dtype=np.uint8)
                
                # Decode the numpy array as an image (cv2 handles the PNG decoding)
                frame = cv2.imdecode(image_buffer, cv2.IMREAD_COLOR)
                
                if frame is not None:
                    # Resize simply to fit screen if the phone resolution is huge
                    # (Optional step: Scale down by 50% for performance)
                    scale_percent = 50 
                    width = int(frame.shape[1] * scale_percent / 100)
                    height = int(frame.shape[0] * scale_percent / 100)
                    dim = (width, height)
                    resized_frame = cv2.resize(frame, dim, interpolation=cv2.INTER_AREA)

                    # 4. Display the frame
                    cv2.imshow('Python scrcpy-lite', resized_frame)
            
            # Close the pipe after reading to prevent leaks
            pipe.terminate()

            # 5. Break loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Cleanup
        cv2.destroyAllWindows()

if __name__ == "__main__":
    mirror = ScreenMirror()
    mirror.start_stream()