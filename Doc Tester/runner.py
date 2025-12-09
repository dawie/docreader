import os
import json
import glob
import argparse
import random
import string
from typing import Dict, Any, List
from datetime import datetime
import pandas as pd
from tqdm import tqdm
from comparators import Comparator, ComparisonResult

class MockExtractor:
    """Simulates an OCR/Extraction engine by reading Ground Truth and adding noise."""
    
    def __init__(self, error_rate: float = 0.05):
        self.error_rate = error_rate

    def extract(self, doc_path: str, ground_truth: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate extraction. 
        In a real scenario, this would send 'doc_path' to an API.
        Here we just mutate 'ground_truth'.
        """
        extracted = {}
        for key, value in ground_truth.items():
            extracted[key] = self._apply_noise(value)
        return extracted

    def _apply_noise(self, value: Any) -> Any:
        # Don't mutate complex structures like lists/dicts for now, just primitives
        if isinstance(value, (dict, list)):
            return value
        
        str_val = str(value)
        if random.random() < self.error_rate:
            # Introduce a simple error
            op = random.choice(['replace', 'delete', 'insert'])
            if len(str_val) == 0:
                op = 'insert'
            
            idx = random.randint(0, len(str_val) - 1) if str_val else 0
            
            if op == 'replace':
                char = random.choice(string.ascii_letters)
                str_val = str_val[:idx] + char + str_val[idx+1:]
            elif op == 'delete':
                str_val = str_val[:idx] + str_val[idx+1:]
            elif op == 'insert':
                char = random.choice(string.ascii_letters)
                str_val = str_val[:idx] + char + str_val[idx:]
        
        return str_val

class TestRunner:
    def __init__(self, input_dir: str):
        self.input_dir = input_dir
        self.comparator = Comparator()
        self.results = []

    def run(self, mock: bool = True):
        # Find all JSON ground truth files
        gt_files = glob.glob(os.path.join(self.input_dir, "**", "*.json"), recursive=True)
        print(f"Found {len(gt_files)} test cases in {self.input_dir}")

        extractor = MockExtractor(error_rate=0.1 if mock else 0.0)

        for gt_file in tqdm(gt_files, desc="Running Tests"):
            with open(gt_file, 'r') as f:
                ground_truth = json.load(f)
            
            # Assume PDF has same name but .pdf extension
            # In a real run, we'd pass this PDF to the extractor
            pdf_path = gt_file.replace('.json', '.pdf')
            
            # Extract
            extracted_data = extractor.extract(pdf_path, ground_truth)
            
            # Compare
            self._compare_doc(os.path.basename(gt_file), ground_truth, extracted_data)

        self._generate_report()

    def _compare_doc(self, filename: str, ground_truth: Dict[str, Any], extracted: Dict[str, Any]):
        # Flatten dicts if necessary, but for now assume flat-ish
        # We recursively compare dictionary fields
        
        def check_field(key, gt_val, ext_val):
            if isinstance(gt_val, dict):
                 # handle nested dicts (like deductions) by recursing? 
                 # For simplicity, skip deeply nested for stats or treat as string
                 pass
            
            # Determine type hint?
            field_type = 'auto'
            if 'date' in key.lower(): field_type = 'date'
            if 'amount' in key.lower() or 'pay' in key.lower() or 'tax' in key.lower(): field_type = 'currency'

            res = self.comparator.compare(gt_val, ext_val, field_type)
            
            self.results.append({
                'Document': filename,
                'Field': key,
                'Match': res.match,
                'Score': res.score,
                'Expected': str(res.expected),
                'Actual': str(res.actual),
                'Message': res.message
            })

        for key, val in ground_truth.items():
            # Skip complex types for simple reporting for now
            if isinstance(val, (dict, list)):
                continue
            
            ext_val = extracted.get(key)
            check_field(key, val, ext_val)

    def _generate_report(self):
        df = pd.DataFrame(self.results)
        
        if df.empty:
            print("No results to report.")
            return

        print("\n=== Test Report ===")
        print(f"Total Fields Checked: {len(df)}")
        print(f"Overall Accuracy: {(df['Match'].mean() * 100):.1f}%")
        
        print("\n--- Field Level Accuracy ---")
        field_stats = df.groupby('Field')['Match'].mean().sort_values() * 100
        print(field_stats)

        print("\n--- Failed Cases (Sample) ---")
        failed = df[~df['Match']].head(10)
        if not failed.empty:
            print(failed[['Document', 'Field', 'Expected', 'Actual']])
        else:
            print("No failures!")

        # Save to CSV
        df.to_csv("test_results.csv", index=False)
        print("\nDetailed results saved to test_results.csv")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Doc Tester Runner")
    parser.add_argument("--input-dir", required=True, help="Directory containing generated docs and ground truth JSONs")
    parser.add_argument("--mock", action="store_true", default=True, help="Use mock extractor with noise")
    
    args = parser.parse_args()
    
    runner = TestRunner(args.input_dir)
    runner.run(mock=args.mock)
