import sys
import argparse
from vision_ocr import VisionOCR
from chat_reconstructor import ChatReconstructor

def main():
    parser = argparse.ArgumentParser(description="Reconstruct chat from image.")
    parser.add_argument("image_path", help="Path to the image file.")
    args = parser.parse_args()

    try:
        ocr = VisionOCR()
        print(f"Processing {args.image_path}...")
        response = ocr.detect_text(args.image_path)

        reconstructor = ChatReconstructor()
        messages = reconstructor.process(response)

        for msg in messages:
            timestamp = msg['timestamp'] if msg['timestamp'] else 'No Time'
            # Format: [Time] Speaker: Text
            print(f"[{timestamp}] {msg['speaker']}: {msg['text']}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
