#!/usr/bin/env python3
"""
Mortgage Sample Document Generator
Generates realistic, synthetic mortgage-related documents for testing OCR and AI systems.
"""
import argparse
import os
import sys
from pathlib import Path
from faker import Faker
from datetime import datetime
import random

# Import all templates
from templates import (
    PayslipTemplate,
    BankStatementTemplate,
    IDCardTemplate,
    UtilityBillTemplate,
    TaxNoticeTemplate
)


# Document type mapping
DOCUMENT_TYPES = {
    'payslip': PayslipTemplate,
    'bank_statement': BankStatementTemplate,
    'id_card': IDCardTemplate,
    'utility_bill': UtilityBillTemplate,
    'tax_notice': TaxNoticeTemplate
}


def setup_faker():
    """Initialize Faker with Australian locale."""
    fake = Faker('en_AU')
    Faker.seed(random.randint(0, 999999))
    return fake


def generate_documents(doc_types, count, output_format, output_dir, apply_variations=True):
    """
    Generate documents of specified types.
    
    Args:
        doc_types: List of document type names
        count: Number of documents to generate per type
        output_format: Output format (pdf, png, jpg)
        output_dir: Base output directory
        apply_variations: Whether to apply styling variations
    """
    fake = setup_faker()
    
    total_generated = 0
    total_failed = 0
    
    print(f"\n{'='*60}")
    print(f"Mortgage Sample Document Generator")
    print(f"{'='*60}")
    print(f"Output Directory: {output_dir}")
    print(f"Output Format: {output_format.upper()}")
    print(f"Documents per type: {count}")
    print(f"Document types: {', '.join(doc_types)}")
    print(f"{'='*60}\n")
    
    for doc_type in doc_types:
        if doc_type not in DOCUMENT_TYPES:
            print(f"⚠️  Warning: Unknown document type '{doc_type}', skipping...")
            continue
        
        print(f"📄 Generating {count} {doc_type.replace('_', ' ').title()} documents...")
        
        # Create type-specific directory
        type_dir = os.path.join(output_dir, doc_type)
        os.makedirs(type_dir, exist_ok=True)
        
        # Get template class
        template_class = DOCUMENT_TYPES[doc_type]
        
        # Generate documents
        for i in range(count):
            try:
                # Create new Faker instance for each document to ensure variety
                doc_fake = setup_faker()
                
                # Create template instance
                template = template_class(doc_fake)
                
                # Generate filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{doc_type}_{i+1:04d}_{timestamp}_{random.randint(1000, 9999)}"
                
                # Generate document
                output_path = template.generate(
                    output_dir=type_dir,
                    filename=filename,
                    output_format=output_format,
                    apply_variations=apply_variations
                )
                
                total_generated += 1
                
                # Progress indicator
                if (i + 1) % 10 == 0 or (i + 1) == count:
                    print(f"   ✓ Generated {i+1}/{count} documents")
                
            except Exception as e:
                total_failed += 1
                print(f"   ✗ Failed to generate document {i+1}: {str(e)}")
                continue
        
        print(f"   ✅ Completed {doc_type.replace('_', ' ').title()}\n")
    
    # Summary
    print(f"{'='*60}")
    print(f"Generation Complete!")
    print(f"{'='*60}")
    print(f"✅ Successfully generated: {total_generated} documents")
    if total_failed > 0:
        print(f"❌ Failed: {total_failed} documents")
    print(f"📁 Output location: {os.path.abspath(output_dir)}")
    print(f"{'='*60}\n")
    
    return total_generated, total_failed


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Generate synthetic mortgage-related documents for testing OCR and AI systems.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate 50 payslips and bank statements as PDFs
  python generate_docs.py --count 50 --types payslip,bank_statement
  
  # Generate all document types as PNG images
  python generate_docs.py --count 100 --types all --format png
  
  # Generate specific types with custom output directory
  python generate_docs.py --count 20 --types id_card,utility_bill --output ./my_docs

Available document types:
  - payslip          Employee payslips
  - bank_statement   Bank account statements
  - id_card          Driver's licenses / ID cards
  - utility_bill     Electricity/gas/water bills
  - tax_notice       Tax assessment notices
  - all              Generate all types
        """
    )
    
    parser.add_argument(
        '--count',
        type=int,
        default=10,
        help='Number of documents to generate per type (default: 10)'
    )
    
    parser.add_argument(
        '--types',
        type=str,
        default='all',
        help='Comma-separated list of document types to generate, or "all" (default: all)'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['pdf', 'png', 'jpg'],
        default='pdf',
        help='Output format (default: pdf)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='./generated_docs',
        help='Output directory (default: ./generated_docs)'
    )
    
    parser.add_argument(
        '--no-variations',
        action='store_true',
        help='Disable styling variations (fonts, noise, etc.)'
    )
    
    args = parser.parse_args()
    
    # Parse document types
    if args.types.lower() == 'all':
        doc_types = list(DOCUMENT_TYPES.keys())
    else:
        doc_types = [t.strip() for t in args.types.split(',')]
    
    # Validate count
    if args.count < 1:
        print("❌ Error: Count must be at least 1")
        sys.exit(1)
    
    # Validate document types
    invalid_types = [t for t in doc_types if t not in DOCUMENT_TYPES]
    if invalid_types:
        print(f"❌ Error: Invalid document types: {', '.join(invalid_types)}")
        print(f"Valid types: {', '.join(DOCUMENT_TYPES.keys())}")
        sys.exit(1)
    
    # Generate documents
    try:
        total_generated, total_failed = generate_documents(
            doc_types=doc_types,
            count=args.count,
            output_format=args.format,
            output_dir=args.output,
            apply_variations=not args.no_variations
        )
        
        # Exit with error code if all failed
        if total_generated == 0 and total_failed > 0:
            sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Generation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
