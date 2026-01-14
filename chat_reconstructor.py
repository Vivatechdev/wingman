import re

class ChatReconstructor:
    def process(self, response):
        """
        Reconstructs chat messages from the OCR response.

        Args:
            response: The Google Cloud Vision API response object.

        Returns:
            list: A list of dictionaries representing messages.
                  Each dict has 'text', 'speaker', 'timestamp'.
        """
        if not response.full_text_annotation or not response.full_text_annotation.pages:
            return []

        page = response.full_text_annotation.pages[0]
        width = page.width

        # If dimensions are missing, estimate them
        if width <= 0:
            xs = []
            for block in page.blocks:
                for v in block.bounding_box.vertices:
                    xs.append(v.x)
            width = max(xs) if xs else 1000

        center_x = width / 2

        messages = []

        # Sort blocks by vertical position (top to bottom)
        blocks = sorted(page.blocks, key=lambda b: self._get_box_y(b))

        for block in blocks:
            text = self._get_text_from_block(block)
            if not text.strip():
                continue

            box_x = self._get_box_center_x(block)

            # Infer speaker
            # Left side is usually the other person ('Them')
            # Right side is usually the user ('Me')
            speaker = 'Them' if box_x < center_x else 'Me'

            timestamp = self._extract_timestamp(text)

            # Basic message structure
            message = {
                'text': text,
                'speaker': speaker,
                'timestamp': timestamp
            }
            messages.append(message)

        return messages

    def _get_box_y(self, block):
        """Returns the minimum Y coordinate of the block."""
        ys = [v.y for v in block.bounding_box.vertices]
        return min(ys) if ys else 0

    def _get_box_center_x(self, block):
        """Returns the center X coordinate of the block."""
        xs = [v.x for v in block.bounding_box.vertices]
        if not xs:
            return 0
        return (min(xs) + max(xs)) / 2

    def _get_text_from_block(self, block):
        """Extracts text from a block, handling spaces and breaks."""
        text_parts = []
        for paragraph in block.paragraphs:
            para_text = ""
            for word in paragraph.words:
                word_text = ""
                for symbol in word.symbols:
                    word_text += symbol.text
                    # We could check symbol.property.detected_break
                    # but typically joining symbols creates the word.
                para_text += word_text + " "
            text_parts.append(para_text.strip())
        return "\n".join(text_parts)

    def _extract_timestamp(self, text):
        """Extracts a timestamp from the text."""
        # Look for patterns like 10:30, 10:30 AM, 10:30 PM
        match = re.search(r'(\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)?)', text)
        if match:
            return match.group(1)
        return None
