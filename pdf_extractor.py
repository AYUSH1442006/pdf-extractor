"""
AI-Powered Document Structuring & Data Extraction
Transforms unstructured PDF documents into structured Excel output.
"""

import pdfplumber
import requests
import json
import pandas as pd
import os
import sys
import argparse
from pathlib import Path
from typing import Optional, Dict, List
import time


class PDFToExcelExtractor:
    """Extract structured data from PDF documents using AI."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the extractor.
        
        Args:
            api_key: Google AI Studio API key. If None, reads from GEMINI_API_KEY env variable.
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key not found. Either pass it as argument or set GEMINI_API_KEY environment variable."
            )
        
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.api_key}"
        self.max_retries = 3
        self.retry_delay = 2  # seconds
    
    def extract_pdf_text(self, pdf_path: str) -> str:
        """
        Extract all text from PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text as string
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
            ValueError: If no text could be extracted
        """
        pdf_file = Path(pdf_path)
        
        if not pdf_file.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        if not pdf_file.suffix.lower() == '.pdf':
            raise ValueError(f"File must be a PDF: {pdf_path}")
        
        print(f"📄 Reading PDF: {pdf_file.name}")
        text = ""
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                print(f"📊 Processing {total_pages} pages...")
                
                for i, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                    print(f"   ✓ Page {i}/{total_pages} extracted")
                    
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
        
        if not text.strip():
            raise ValueError("No text could be extracted from PDF. The file may be image-based (OCR required).")
        
        print(f"✅ Extracted {len(text)} characters from {total_pages} pages\n")
        return text
    
    def call_gemini_api(self, prompt: str) -> Optional[str]:
        """
        Call Gemini API with retry logic.
        
        Args:
            prompt: The prompt to send to Gemini
            
        Returns:
            API response text or None if all retries failed
        """
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.05,
                "topP": 0.9,
            }
        }
        
        for attempt in range(self.max_retries):
            try:
                print(f"🤖 Calling Gemini API (attempt {attempt + 1}/{self.max_retries})...")
                response = requests.post(self.api_url, json=payload, timeout=180)
                response.raise_for_status()
                data = response.json()
                
                if "candidates" not in data:
                    print(f"❌ API Error: {data}")
                    if attempt < self.max_retries - 1:
                        print(f"   Retrying in {self.retry_delay} seconds...")
                        time.sleep(self.retry_delay)
                        continue
                    return None
                
                result = data["candidates"][0]["content"]["parts"][0]["text"]
                print("✅ API call successful\n")
                return result
                
            except requests.exceptions.Timeout:
                print(f"⏱️ Request timed out")
                if attempt < self.max_retries - 1:
                    print(f"   Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                    
            except requests.exceptions.RequestException as e:
                print(f"❌ Request error: {str(e)}")
                if attempt < self.max_retries - 1:
                    print(f"   Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                    
            except Exception as e:
                print(f"❌ Unexpected error: {str(e)}")
                return None
        
        print("❌ All retry attempts failed")
        return None
    
    def parse_json_response(self, response_text: str) -> Optional[List[Dict]]:
        """
        Parse JSON from API response.
        
        Args:
            response_text: Raw response from API
            
        Returns:
            Parsed JSON data or None if parsing failed
        """
        if not response_text:
            print("❌ Empty response from API")
            return None
        
        try:
            # Clean response
            cleaned = response_text.replace("```json", "").replace("```", "").strip()
            
            # Find JSON array
            start = cleaned.find("[")
            end = cleaned.rfind("]") + 1
            
            if start == -1 or end == 0:
                print("❌ No JSON array found in response")
                print(f"Response preview: {response_text[:500]}")
                return None
            
            json_str = cleaned[start:end]
            data = json.loads(json_str)
            
            if not data:
                print("❌ Empty data array in response")
                return None
            
            print(f"✅ Parsed {len(data)} data entries\n")
            return data
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {str(e)}")
            print(f"Response preview: {response_text[:1000]}")
            return None
            
        except Exception as e:
            print(f"❌ Unexpected parsing error: {str(e)}")
            return None
    
    def save_to_excel(self, data: List[Dict], output_path: str) -> bool:
        """
        Save extracted data to Excel file.
        
        Args:
            data: List of dictionaries with Key, Value, Comments
            output_path: Path for output Excel file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            df = pd.DataFrame(data)
            
            # Ensure required columns exist
            expected_columns = ["Key", "Value", "Comments"]
            for col in expected_columns:
                if col not in df.columns:
                    df[col] = ""
            
            # Reorder columns
            df = df[expected_columns]
            
            # Save to Excel
            output_file = Path(output_path)
            df.to_excel(output_file, index=False, engine='openpyxl')
            
            print(f"✅ Excel file saved: {output_file.absolute()}")
            print(f"   Total rows: {len(df)}")
            print(f"   Columns: {', '.join(df.columns.tolist())}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error saving Excel file: {str(e)}")
            return False
    
    def create_extraction_prompt(self, text: str) -> str:
        """
        Create the prompt for Gemini API.
        
        Args:
            text: Extracted PDF text
            
        Returns:
            Formatted prompt string
        """
        return f"""
Extract ALL information from this document as key-value pairs. Follow these examples EXACTLY:

EXAMPLE OUTPUT FORMAT (study these carefully):
[
  {{"Key": "Name", "Value": "Vijay Kumar", "Comments": ""}},
  {{"Key": "First Name", "Value": "Vijay", "Comments": ""}},
  {{"Key": "Last Name", "Value": "Kumar", "Comments": ""}},
  {{"Key": "Birth Date", "Value": "March 15, 1989", "Comments": ""}},
  {{"Key": "Birth Date", "Value": "1989-03-1", "Comments": "for easy parsing"}},
  {{"Key": "Birth Place", "Value": "Jaipur", "Comments": ""}},
  {{"Key": "Birth Place", "Value": "Rajasthan", "Comments": ""}},
  {{"Key": "Age", "Value": "35 years o", "Comments": "as of 2024"}},
  {{"Key": "Age (purpc", "Value": "key demog", "Comments": "for analytical purposes"}},
  {{"Key": "Birthplace", "Value": "Pink City o", "Comments": "provides valuable regional profiling context"}},
  {{"Key": "Blood Gro", "Value": "O+", "Comments": "noted for emergency contact purposes"}},
  {{"Key": "Citizenship", "Value": "Indian nati", "Comments": "important for understanding work authorization"}},
  {{"Key": "High Schoo", "Value": "St. Xavier's School, Jaipur", "Comments": ""}},
  {{"Key": "High Schoo", "Value": "12th standard", "Comments": ""}},
  {{"Key": "High Schoo", "Value": "2007", "Comments": ""}},
  {{"Key": "High Schoo", "Value": "92.5%", "Comments": "outstanding, in board examinations"}},
  {{"Key": "Certificati", "Value": "AWS Solut", "Comments": "exam passed in 2019"}},
  {{"Key": "Technical !", "Value": "SQL", "Comments": "expertise"}},
  {{"Key": "SQL Rating", "Value": "10 out of 1", "Comments": "perfect, reflecting daily usage"}}
]

CRITICAL RULES:
1. Keys should be SHORT and sometimes truncated (max 10-12 chars) like in examples
2. Values should be CONCISE, sometimes truncated (max 15-20 chars) like in examples  
3. Comments should be SHORT phrases, not full sentences (max 100 chars)
4. Create MULTIPLE entries for related data (see examples - Birth Date appears twice with different formats)
5. Extract EVERYTHING: names, dates, places, education, work history, skills, certifications, scores, years
6. Preserve original wording - do not paraphrase or summarize
7. If a section has multiple items (like skills or subjects), create separate entries for each
8. Output ONLY valid JSON array, nothing else before or after

DOCUMENT TEXT:
{text}
"""
    
    def process(self, input_pdf: str, output_excel: str) -> bool:
        """
        Main processing pipeline.
        
        Args:
            input_pdf: Path to input PDF file
            output_excel: Path for output Excel file
            
        Returns:
            True if successful, False otherwise
        """
        print("=" * 70)
        print("AI-Powered Document Structuring & Data Extraction")
        print("=" * 70)
        print()
        
        try:
            # Step 1: Extract text from PDF
            text = self.extract_pdf_text(input_pdf)
            
            # Step 2: Create prompt and call API
            prompt = self.create_extraction_prompt(text)
            response = self.call_gemini_api(prompt)
            
            if not response:
                print("❌ Failed to get response from API")
                return False
            
            # Step 3: Parse JSON response
            data = self.parse_json_response(response)
            
            if not data:
                print("❌ Failed to parse response data")
                return False
            
            # Step 4: Save to Excel
            success = self.save_to_excel(data, output_excel)
            
            if success:
                print()
                print("=" * 70)
                print("✅ Processing completed successfully!")
                print("=" * 70)
            
            return success
            
        except FileNotFoundError as e:
            print(f"❌ File not found: {str(e)}")
            return False
            
        except ValueError as e:
            print(f"❌ Value error: {str(e)}")
            return False
            
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False


def main():
    """Command-line interface."""
    parser = argparse.ArgumentParser(
        description="AI-Powered PDF to Excel Extractor",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Using environment variable for API key
  export GEMINI_API_KEY="your-api-key-here"
  python pdf_extractor.py input.pdf output.xlsx
  
  # Passing API key as argument
  python pdf_extractor.py input.pdf output.xlsx --api-key "your-api-key-here"
  
  # Using default output filename
  python pdf_extractor.py input.pdf
        """
    )
    
    parser.add_argument(
        "input_pdf",
        help="Path to input PDF file"
    )
    
    parser.add_argument(
        "output_excel",
        nargs="?",
        default="output.xlsx",
        help="Path for output Excel file (default: output.xlsx)"
    )
    
    parser.add_argument(
        "--api-key",
        help="Google AI Studio API key (or set GEMINI_API_KEY environment variable)"
    )
    
    args = parser.parse_args()
    
    try:
        extractor = PDFToExcelExtractor(api_key=args.api_key)
        success = extractor.process(args.input_pdf, args.output_excel)
        sys.exit(0 if success else 1)
        
    except ValueError as e:
        print(f"❌ Error: {str(e)}")
        print("\nPlease set your API key either:")
        print("  1. As environment variable: export GEMINI_API_KEY='your-key'")
        print("  2. As command argument: --api-key 'your-key'")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n❌ Process interrupted by user")
        sys.exit(1)


if __name__ == "__main__":
    main()