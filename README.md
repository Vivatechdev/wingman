# Vision Chat Reconstructor

This tool uses Google Cloud Vision API to extract text from chat screenshots and reconstruct the conversation.

## Features

- Uses Google Cloud Vision API for OCR.
- Extracts text blocks and identifies message boundaries.
- Infers speaker based on message position (Left = Them, Right = Me).
- Detects timestamps.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up Google Cloud Credentials:
   - Create a Google Cloud Project and enable Vision API.
   - Download the service account key (JSON).
   - Set the environment variable:
     ```bash
     export GOOGLE_APPLICATION_CREDENTIALS="path/to/key.json"
     ```

## Usage

```bash
python main.py path/to/image.jpg
```

## Limitations

- **Heuristics**: The chat reconstruction relies on simple heuristics (horizontal position for speaker, vertical position for order). It may not work for all chat layouts (e.g., group chats with avatars on one side, or center-aligned system messages).
- **OCR Accuracy**: Depends on the quality of the image and Google Vision's ability to detect text blocks correctly.
- **Timestamps**: Timestamp detection uses a simple regex (`HH:MM`) and might miss other formats or date headers.
- **Cost**: Uses Google Cloud Vision API which may incur costs.
- **Message Grouping**: Assumes that Google Vision correctly segments text blocks corresponding to message bubbles. Over-segmentation or under-segmentation by the OCR engine can lead to split or merged messages.
