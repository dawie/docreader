# Mortgage Sample Document Generator

A Python-based tool that creates realistic, synthetic mortgage-related documents for testing OCR and AI data extraction systems.

## Features

- Generate 5+ document types (payslips, bank statements, ID cards, utility bills, tax notices)
- Synthetic data using Faker library
- Styling variations (fonts, layouts, noise)
- Batch generation support
- Multiple export formats (PDF, JPG, PNG)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Generate 50 payslips and bank statements:
```bash
python generate_docs.py --count 50 --types payslip,bank_statement
```

Generate all document types:
```bash
python generate_docs.py --count 100 --types all
```

Generate specific types with custom output format:
```bash
python generate_docs.py --count 20 --types id_card,utility_bill --format pdf
```

## Available Document Types

- `payslip` - Employee payslips
- `bank_statement` - Bank account statements
- `id_card` - Driver's licenses / ID cards
- `utility_bill` - Electricity/gas/water bills
- `tax_notice` - Tax assessment notices

## Output

Documents are saved to `generated_docs/` directory organized by type.

## Requirements

- Python 3.11+
- See `requirements.txt` for dependencies
