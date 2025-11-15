#!/usr/bin/env python3
"""
Example usage of the PDF Text Replacer

This script demonstrates how to use the PDFTextReplacer class
programmatically instead of via command line.
"""

from pdf_text_replacer import PDFTextReplacer
import sys


def main():
    # Example 1: Basic usage
    print("Example 1: Basic PDF conversion")
    print("-" * 50)

    input_pdf = "input.pdf"
    output_pdf = "output.pdf"

    # Create replacer instance with default DPI (300)
    replacer = PDFTextReplacer(input_pdf, output_pdf)

    try:
        # Process the PDF
        replacer.process()
        print(f"\nSuccess! Output saved to: {output_pdf}\n")
    except FileNotFoundError:
        print(f"\nError: Input file '{input_pdf}' not found")
        print("Please create a PDF file named 'input.pdf' in the current directory\n")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}\n")
        sys.exit(1)

    # Example 2: High-quality conversion with custom DPI
    print("\nExample 2: High-quality conversion (DPI=400)")
    print("-" * 50)

    input_pdf2 = "input.pdf"
    output_pdf2 = "output_high_quality.pdf"

    # Create replacer with higher DPI for better quality
    replacer2 = PDFTextReplacer(input_pdf2, output_pdf2, dpi=400)

    try:
        replacer2.process()
        print(f"\nSuccess! High-quality output saved to: {output_pdf2}\n")
    except FileNotFoundError:
        print(f"Skipping example 2 (input file not found)")
    except Exception as e:
        print(f"\nError in example 2: {e}\n")


if __name__ == '__main__':
    main()
