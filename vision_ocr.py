import io
from google.cloud import vision

class VisionOCR:
    def __init__(self, client=None):
        """
        Initialize the VisionOCR client.
        Args:
            client: Optional vision.ImageAnnotatorClient instance.
                    If None, a new one is created.
        """
        self.client = client or vision.ImageAnnotatorClient()

    def detect_text(self, image_source):
        """
        Detects text in an image using Google Cloud Vision API.

        Args:
            image_source (str or bytes): File path to the image or image content in bytes.

        Returns:
            list: A list of text annotations. The first element is the full text.
                  Each element acts like an EntityAnnotation.
        """
        if isinstance(image_source, str):
            with io.open(image_source, 'rb') as image_file:
                content = image_file.read()
        elif isinstance(image_source, bytes):
            content = image_source
        else:
            raise ValueError("image_source must be a file path (str) or bytes.")

        image = vision.Image(content=content)

        # performs text detection on the image file
        response = self.client.text_detection(image=image)

        if response.error.message:
            raise Exception(
                '{}\nFor more info on error messages, check: '
                'https://cloud.google.com/apis/design/errors'.format(
                    response.error.message))

        return response
