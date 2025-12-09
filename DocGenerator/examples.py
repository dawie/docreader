"""
Example usage of the Mortgage Sample Document Generator.
This script demonstrates various ways to use the generator.
"""
import subprocess
import os

def run_example(description, command):
    """Run an example command."""
    print(f"\n{'='*60}")
    print(f"Example: {description}")
    print(f"{'='*60}")
    print(f"Command: {command}\n")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    print()

# Example 1: Generate 10 payslips as PDFs
run_example(
    "Generate 10 payslips as PDF documents",
    "py generate_docs.py --count 10 --types payslip --format pdf"
)

# Example 2: Generate all document types
run_example(
    "Generate 5 of each document type",
    "py generate_docs.py --count 5 --types all --format pdf"
)

# Example 3: Generate specific types as images
run_example(
    "Generate bank statements and utility bills as PNG images",
    "py generate_docs.py --count 3 --types bank_statement,utility_bill --format png"
)

# Example 4: Generate with custom output directory
run_example(
    "Generate documents to a custom directory",
    "py generate_docs.py --count 2 --types payslip --output ./custom_output"
)

print("\n" + "="*60)
print("All examples completed!")
print("="*60)
print(f"\nGenerated documents can be found in:")
print(f"  - ./generated_docs/")
print(f"  - ./custom_output/")
print("\nEach document includes:")
print(f"  - The document file (PDF/PNG/JPG)")
print(f"  - A JSON metadata file with ground truth data")
