"""
Demo script showing various usage examples of the PDF Extractor
"""

from pdf_extractor import PDFToExcelExtractor
import os
import sys


def demo_basic_usage():
    """Demonstrate basic usage."""
    print("=" * 70)
    print("DEMO 1: Basic Usage")
    print("=" * 70)
    print()
    
    # Initialize extractor
    extractor = PDFToExcelExtractor()
    
    # Process a file
    success = extractor.process(
        input_pdf="Data Input.pdf",
        output_excel="demo_output_1.xlsx"
    )
    
    if success:
        print("\n✅ Demo 1 completed successfully!")
    else:
        print("\n❌ Demo 1 failed")
    
    return success


def demo_custom_api_key():
    """Demonstrate using custom API key."""
    print("\n" + "=" * 70)
    print("DEMO 2: Custom API Key")
    print("=" * 70)
    print()
    
    
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("⚠️  Skipping - no API key available")
        return False
    
    extractor = PDFToExcelExtractor(api_key=api_key)
    
    success = extractor.process(
        input_pdf="Data Input.pdf",
        output_excel="demo_output_2.xlsx"
    )
    
    if success:
        print("\n✅ Demo 2 completed successfully!")
    else:
        print("\n❌ Demo 2 failed")
    
    return success


def demo_error_handling():
    """Demonstrate error handling."""
    print("\n" + "=" * 70)
    print("DEMO 3: Error Handling")
    print("=" * 70)
    print()
    
    extractor = PDFToExcelExtractor()
    
    
    print("Test 1: Processing non-existent file...")
    success = extractor.process(
        input_pdf="nonexistent.pdf",
        output_excel="demo_output_3.xlsx"
    )
    print(f"Result: {'Failed as expected ✓' if not success else 'Unexpected success'}")
    
    
    print("\nTest 2: Processing non-PDF file...")
    
    with open("test.txt", "w") as f:
        f.write("This is not a PDF")
    
    success = extractor.process(
        input_pdf="test.txt",
        output_excel="demo_output_4.xlsx"
    )
    print(f"Result: {'Failed as expected ✓' if not success else 'Unexpected success'}")
    
    
    if os.path.exists("test.txt"):
        os.remove("test.txt")
    
    print("\n✅ Demo 3 completed!")
    return True


def demo_step_by_step():
    """Demonstrate step-by-step processing."""
    print("\n" + "=" * 70)
    print("DEMO 4: Step-by-Step Processing")
    print("=" * 70)
    print()
    
    try:
        extractor = PDFToExcelExtractor()
        
        
        print("Step 1: Extracting text from PDF...")
        text = extractor.extract_pdf_text("Data Input.pdf")
        print(f"✓ Extracted {len(text)} characters")
        print(f"Preview: {text[:200]}...")
        print()
        
        
        print("Step 2: Creating AI prompt...")
        prompt = extractor.create_extraction_prompt(text)
        print(f"✓ Prompt created ({len(prompt)} characters)")
        print()
        

        print("Step 3: Calling Gemini API...")
        response = extractor.call_gemini_api(prompt)
        if response:
            print(f"✓ Received response ({len(response)} characters)")
            print(f"Preview: {response[:200]}...")
        else:
            print("✗ API call failed")
            return False
        print()
        
        
        print("Step 4: Parsing JSON response...")
        data = extractor.parse_json_response(response)
        if data:
            print(f"✓ Parsed {len(data)} data entries")
            print(f"Sample entry: {data[0]}")
        else:
            print("✗ Parsing failed")
            return False
        print()
        
        
        print("Step 5: Saving to Excel...")
        success = extractor.save_to_excel(data, "demo_output_5.xlsx")
        if success:
            print("✓ Excel file saved")
        else:
            print("✗ Save failed")
            return False
        
        print("\n✅ Demo 4 completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Demo 4 failed: {str(e)}")
        return False


def demo_comparison():
    """Compare multiple extractions."""
    print("\n" + "=" * 70)
    print("DEMO 5: Quality Comparison")
    print("=" * 70)
    print()
    
    import pandas as pd
    
    try:
        # Process the same file
        extractor = PDFToExcelExtractor()
        success = extractor.process("Data Input.pdf", "demo_output_6.xlsx")
        
        if not success:
            print("❌ Processing failed")
            return False
        
        
        df = pd.read_excel("demo_output_6.xlsx")
        
        print("📊 Quality Metrics:")
        print(f"   Total rows extracted: {len(df)}")
        print(f"   Total columns: {len(df.columns)}")
        print(f"   Column names: {', '.join(df.columns.tolist())}")
        print()
        
        print("📈 Data Coverage:")
        print(f"   Keys with values: {(df['Value'].notna() & (df['Value'] != '')).sum()}")
        print(f"   Entries with comments: {(df['Comments'].notna() & (df['Comments'] != '')).sum()}")
        print(f"   Unique keys: {df['Key'].nunique()}")
        print()
        
        print("🔍 Sample Data:")
        print(df.head(10).to_string(index=False))
        
        print("\n✅ Demo 5 completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Demo 5 failed: {str(e)}")
        return False


def main():
    """Run all demos."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "PDF to Excel Extractor - Demo Suite" + " " * 18 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    
    if not os.getenv("GEMINI_API_KEY"):
        print("⚠️  Warning: GEMINI_API_KEY not set")
        print("Please set it before running demos:")
        print("  export GEMINI_API_KEY='your-api-key'")
        print()
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    
    if not os.path.exists("Data Input.pdf"):
        print("❌ Error: 'Data Input.pdf' not found")
        print("Please place the PDF file in the current directory")
        sys.exit(1)
    
    demos = [
        ("Basic Usage", demo_basic_usage),
        ("Custom API Key", demo_custom_api_key),
        ("Error Handling", demo_error_handling),
        ("Step-by-Step", demo_step_by_step),
        ("Quality Comparison", demo_comparison),
    ]
    
    results = {}
    
    for name, demo_func in demos:
        try:
            results[name] = demo_func()
        except KeyboardInterrupt:
            print("\n\n❌ Demo interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Demo failed with error: {str(e)}")
            results[name] = False
    
    
    print("\n" + "=" * 70)
    print("DEMO SUMMARY")
    print("=" * 70)
    print()
    
    for name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status}  {name}")
    
    total = len(results)
    passed = sum(1 for r in results.values() if r)
    
    print()
    print(f"Total: {passed}/{total} demos passed")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()