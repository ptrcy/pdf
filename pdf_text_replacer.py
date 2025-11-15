#!/usr/bin/env python3
"""
PDF Text Replacer using Tesseract OCR

This program extracts text from image-based PDFs using Tesseract OCR
and creates a new PDF with searchable text while preserving real images.
"""

import os
import sys
import argparse
from typing import List, Tuple, Dict
from pdf2image import convert_from_path
from PIL import Image
import pytesseract
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
import fitz  # PyMuPDF
import io


class PDFTextReplacer:
    """Main class for replacing image-based text with searchable text in PDFs"""

    def __init__(self, input_pdf: str, output_pdf: str, dpi: int = 300):
        """
        Initialize the PDF text replacer

        Args:
            input_pdf: Path to input PDF file
            output_pdf: Path to output PDF file
            dpi: Resolution for rendering PDF pages (higher = better quality)
        """
        self.input_pdf = input_pdf
        self.output_pdf = output_pdf
        self.dpi = dpi

    def extract_images_from_page(self, pdf_document: fitz.Document, page_num: int) -> List[Dict]:
        """
        Extract actual images from a PDF page

        Args:
            pdf_document: PyMuPDF document object
            page_num: Page number (0-indexed)

        Returns:
            List of dictionaries containing image data and positions
        """
        page = pdf_document[page_num]
        images = []

        # Get all images on the page
        image_list = page.get_images(full=True)

        for img_index, img_info in enumerate(image_list):
            xref = img_info[0]

            # Get image bbox (position on page)
            img_rects = page.get_image_rects(xref)

            # Extract image data
            base_image = pdf_document.extract_image(xref)
            image_bytes = base_image["image"]

            # Convert to PIL Image
            pil_image = Image.open(io.BytesIO(image_bytes))

            for rect in img_rects:
                images.append({
                    'image': pil_image,
                    'bbox': rect,  # fitz.Rect object
                    'xref': xref
                })

        return images

    def ocr_image(self, image: Image.Image) -> List[Dict]:
        """
        Perform OCR on an image and get text with positions

        Args:
            image: PIL Image object

        Returns:
            List of dictionaries containing text and position data
        """
        # Get detailed OCR data using pytesseract
        ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

        text_elements = []
        n_boxes = len(ocr_data['text'])

        for i in range(n_boxes):
            # Filter out empty or low-confidence text
            if int(ocr_data['conf'][i]) > 30 and ocr_data['text'][i].strip():
                text_elements.append({
                    'text': ocr_data['text'][i],
                    'left': ocr_data['left'][i],
                    'top': ocr_data['top'][i],
                    'width': ocr_data['width'][i],
                    'height': ocr_data['height'][i],
                    'conf': ocr_data['conf'][i]
                })

        return text_elements

    def is_text_region(self, bbox: fitz.Rect, text_elements: List[Dict],
                       page_width: int, page_height: int, threshold: float = 0.5) -> bool:
        """
        Determine if an image region contains primarily text or is a real image

        Args:
            bbox: Bounding box of the image
            text_elements: OCR text elements
            page_width: Width of the page in pixels
            page_height: Height of the page in pixels
            threshold: Minimum overlap ratio to consider it text

        Returns:
            True if region contains text, False if it's a real image
        """
        # Convert bbox coordinates to pixel space
        img_left = bbox.x0
        img_top = bbox.y0
        img_right = bbox.x1
        img_bottom = bbox.y1

        # Calculate overlap with text regions
        total_text_area = 0
        image_area = (img_right - img_left) * (img_bottom - img_top)

        if image_area == 0:
            return False

        for elem in text_elements:
            # Check if text overlaps with image bbox
            text_left = elem['left']
            text_top = elem['top']
            text_right = text_left + elem['width']
            text_bottom = text_top + elem['height']

            # Calculate intersection
            overlap_left = max(img_left, text_left)
            overlap_top = max(img_top, text_top)
            overlap_right = min(img_right, text_right)
            overlap_bottom = min(img_bottom, text_bottom)

            if overlap_right > overlap_left and overlap_bottom > overlap_top:
                overlap_area = (overlap_right - overlap_left) * (overlap_bottom - overlap_top)
                total_text_area += overlap_area

        # If significant text overlap, consider it a text region
        return (total_text_area / image_area) > threshold

    def create_pdf_with_text(self, pages_data: List[Dict], output_path: str):
        """
        Create a new PDF with searchable text and preserved images

        Args:
            pages_data: List of dictionaries containing page data
            output_path: Path to save the output PDF
        """
        c = canvas.Canvas(output_path)

        for page_data in pages_data:
            page_width = page_data['width']
            page_height = page_data['height']

            # Set page size
            c.setPageSize((page_width, page_height))

            # Draw background (the original page as image, optional)
            # We'll skip this to create a cleaner PDF with just text and images

            # Add text elements
            for text_elem in page_data['text_elements']:
                x = text_elem['left']
                # PDF coordinates are bottom-up, so we need to flip y
                y = page_height - text_elem['top'] - text_elem['height']

                # Estimate font size based on height
                font_size = text_elem['height'] * 0.8

                # Set font
                c.setFont("Helvetica", font_size)

                # Draw text
                c.drawString(x, y, text_elem['text'])

            # Add preserved images
            for img_data in page_data['images']:
                bbox = img_data['bbox']
                image = img_data['image']

                # Convert to ReportLab ImageReader
                img_reader = ImageReader(image)

                # PDF coordinates are bottom-up
                x = bbox.x0
                y = page_height - bbox.y1
                width = bbox.x1 - bbox.x0
                height = bbox.y1 - bbox.y0

                # Draw image
                c.drawImage(img_reader, x, y, width=width, height=height)

            c.showPage()

        c.save()

    def process(self):
        """
        Main processing function to convert PDF with image text to searchable PDF
        """
        print(f"Processing: {self.input_pdf}")
        print(f"DPI: {self.dpi}")

        # Open PDF with PyMuPDF to extract images
        pdf_document = fitz.open(self.input_pdf)

        # Convert PDF pages to images for OCR
        print("Converting PDF pages to images...")
        page_images = convert_from_path(self.input_pdf, dpi=self.dpi)

        pages_data = []

        for page_num, page_image in enumerate(page_images):
            print(f"Processing page {page_num + 1}/{len(page_images)}...")

            # Get page dimensions
            page_width, page_height = page_image.size

            # Extract images from original PDF
            original_images = self.extract_images_from_page(pdf_document, page_num)

            # Perform OCR on the entire page
            print(f"  Running OCR on page {page_num + 1}...")
            text_elements = self.ocr_image(page_image)

            # Filter out images that are actually text regions
            real_images = []
            for img_data in original_images:
                # Scale bbox from PDF coordinates to image coordinates
                pdf_page = pdf_document[page_num]
                pdf_width = pdf_page.rect.width
                pdf_height = pdf_page.rect.height

                scale_x = page_width / pdf_width
                scale_y = page_height / pdf_height

                # Scaled bbox for comparison
                scaled_bbox = fitz.Rect(
                    img_data['bbox'].x0 * scale_x,
                    img_data['bbox'].y0 * scale_y,
                    img_data['bbox'].x1 * scale_x,
                    img_data['bbox'].y1 * scale_y
                )

                # Check if this is a real image or just text
                if not self.is_text_region(scaled_bbox, text_elements, page_width, page_height):
                    real_images.append(img_data)
                    print(f"  Preserving image at ({img_data['bbox'].x0:.1f}, {img_data['bbox'].y0:.1f})")

            pages_data.append({
                'width': page_width,
                'height': page_height,
                'text_elements': text_elements,
                'images': real_images
            })

        pdf_document.close()

        # Create new PDF with searchable text
        print(f"Creating output PDF: {self.output_pdf}")
        self.create_pdf_with_text(pages_data, self.output_pdf)

        print("Done!")


def main():
    """Main entry point for the program"""
    parser = argparse.ArgumentParser(
        description='Replace image-based text in PDFs with searchable text using Tesseract OCR'
    )
    parser.add_argument('input', help='Input PDF file')
    parser.add_argument('output', help='Output PDF file')
    parser.add_argument('--dpi', type=int, default=300,
                       help='DPI for rendering PDF pages (default: 300)')

    args = parser.parse_args()

    # Check if input file exists
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found")
        sys.exit(1)

    # Check if Tesseract is installed
    try:
        pytesseract.get_tesseract_version()
    except Exception as e:
        print("Error: Tesseract OCR is not installed or not in PATH")
        print("Please install Tesseract: https://github.com/tesseract-ocr/tesseract")
        sys.exit(1)

    # Process the PDF
    replacer = PDFTextReplacer(args.input, args.output, args.dpi)
    replacer.process()


if __name__ == '__main__':
    main()
