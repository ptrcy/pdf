# PDF Text Replacer with Tesseract OCR

A Python program that converts image-based PDFs into searchable PDFs by using Tesseract OCR to detect and extract text, then replacing image-based text with actual selectable text while preserving real images.

## Features

- **OCR Text Extraction**: Uses Tesseract to extract text from image-based PDFs
- **Text Replacement**: Replaces image-based text with searchable, selectable text
- **Image Preservation**: Keeps real images (photos, diagrams, etc.) in their original positions
- **Intelligent Detection**: Automatically distinguishes between text regions and actual images
- **Configurable DPI**: Adjustable resolution for OCR accuracy

## How It Works

1. **Page Rendering**: Converts each PDF page to a high-resolution image
2. **OCR Processing**: Uses Tesseract to extract text with position information
3. **Image Extraction**: Extracts all images from the original PDF using PyMuPDF
4. **Smart Filtering**: Distinguishes between text regions and real images
5. **PDF Generation**: Creates a new PDF with:
   - Searchable text positioned where it was detected
   - Real images preserved in their original locations

## Requirements

### System Requirements

- Python 3.7 or higher
- Tesseract OCR engine
- Poppler (for PDF to image conversion)

### Installing Tesseract

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install tesseract
brew install poppler
```

**Windows:**
- Download Tesseract installer from: https://github.com/UB-Mannheim/tesseract/wiki
- Download Poppler from: https://github.com/oschwartz10612/poppler-windows/releases
- Add both to your system PATH

### Python Dependencies

Install Python dependencies using pip:

```bash
pip install -r requirements.txt
```

## Installation

1. Clone or download this repository
2. Install system requirements (Tesseract and Poppler)
3. Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python pdf_text_replacer.py input.pdf output.pdf
```

### With Custom DPI

Higher DPI provides better OCR accuracy but takes longer to process:

```bash
python pdf_text_replacer.py input.pdf output.pdf --dpi 400
```

### Command Line Options

- `input`: Input PDF file path (required)
- `output`: Output PDF file path (required)
- `--dpi`: DPI for rendering pages (default: 300, recommended: 200-400)

### Examples

**Convert a scanned document:**
```bash
python pdf_text_replacer.py scanned_document.pdf searchable_document.pdf
```

**High-quality conversion:**
```bash
python pdf_text_replacer.py scanned_document.pdf searchable_document.pdf --dpi 400
```

**Quick conversion (lower quality):**
```bash
python pdf_text_replacer.py scanned_document.pdf searchable_document.pdf --dpi 200
```

## How the Program Works

### Text Detection

The program uses Tesseract's detailed output to get:
- Text content
- Position (x, y coordinates)
- Size (width, height)
- Confidence level

Only text with confidence > 30% is included in the output.

### Image Preservation

The program extracts all images from the original PDF and analyzes whether each image is:
- **Text region**: An image that primarily contains text (will be replaced with searchable text)
- **Real image**: A photo, diagram, or illustration (will be preserved)

Images with >50% text overlap are considered text regions and replaced.

### Output Quality

The output PDF contains:
- Searchable, selectable text
- Preserved images in original positions
- Clean layout without unnecessary background images

## Limitations

- Font styles are not preserved (text is rendered in Helvetica)
- Complex layouts may have minor positioning differences
- Very low-quality scans may have OCR errors
- Right-to-left languages require additional Tesseract configuration

## Troubleshooting

### "Tesseract OCR is not installed"

Make sure Tesseract is installed and in your system PATH. Test with:
```bash
tesseract --version
```

### "PDF conversion failed"

Ensure Poppler is installed. Test with:
```bash
pdftoppm -h
```

### Poor OCR Quality

Try increasing the DPI:
```bash
python pdf_text_replacer.py input.pdf output.pdf --dpi 400
```

### Missing Text

Lower the confidence threshold in `pdf_text_replacer.py` (line 104):
```python
if int(ocr_data['conf'][i]) > 20:  # Changed from 30 to 20
```

## Advanced Configuration

### Multiple Languages

To OCR documents in other languages, install the language pack:

```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr-fra  # French
sudo apt-get install tesseract-ocr-deu  # German
sudo apt-get install tesseract-ocr-spa  # Spanish
```

Then modify the `ocr_image` method to specify the language:
```python
ocr_data = pytesseract.image_to_data(image, lang='fra', output_type=pytesseract.Output.DICT)
```

## License

This project is open source and available for educational and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.
