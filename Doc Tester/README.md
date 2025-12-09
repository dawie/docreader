# Doc Tester

Automated Quality Assurance framework for the Document Reader system.

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
## Usage

1. **Generate Test Data** (using DocGenerator):
   ```bash
   # From DocGenerator directory
   python generate_docs.py --count 10 --types all --output ./generated_docs
   ```

2. **Run Doc Tester**:
   ```bash
   # From Doc Tester directory
   python runner.py --input-dir ../DocGenerator/generated_docs --mock
   ```

   Arguments:
   - `--input-dir`: Path to the directory containing pairs of `.pdf` and `.json` files.
   - `--mock`: (Optional) Use a mock extractor with simulated errors (for testing the framework itself). Omit this flag to use real extraction (once integrated).

