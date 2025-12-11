"""
Master Test Runner - All Tasks
Runs all test suites for the Digital Signal Processing project
"""
import sys
import subprocess
import os

def run_test_suite(name, script_path):
    """Run a test suite and return success status"""
    print("\n" + "="*80)
    print(f"RUNNING: {name}")
    print("="*80)
    
    if not os.path.exists(script_path):
        print(f"[!] Test script not found: {script_path}")
        return False
    
    try:
        # Use Anaconda Python
        python_exe = "D:/apps/anaconda/python.exe" if os.path.exists("D:/apps/anaconda/python.exe") else sys.executable
        
        result = subprocess.run(
            [python_exe, script_path],
            capture_output=False,
            text=True,
            timeout=60
        )
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print(f"\n[X] {name} TIMEOUT (>60s)")
        return False
    except Exception as e:
        print(f"\n[X] {name} ERROR: {e}")
        return False


def main():
    """Run all test suites"""
    print("="*80)
    print("DIGITAL SIGNAL PROCESSING - MASTER TEST RUNNER")
    print("="*80)
    print("\nThis will run all test suites:")
    print("  • Task 6: Time Domain Operations")
    print("  • Task 8: FIR Filtering and Resampling")
    print("="*80)
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    results = {}
    
    # Task 6 Tests
    task6_script = os.path.join(base_dir, "test_time_domain.py")
    if os.path.exists(task6_script):
        results["Task 6 (Time Domain)"] = run_test_suite("Task 6 - Time Domain Operations", task6_script)
    else:
        print(f"\n[!] Task 6 test script not found: {task6_script}")
        results["Task 6 (Time Domain)"] = None
    
    # Task 8 Tests
    task8_script = os.path.join(base_dir, "test_task8.py")
    if os.path.exists(task8_script):
        results["Task 8 (Filtering/Resampling)"] = run_test_suite("Task 8 - FIR Filtering and Resampling", task8_script)
    else:
        print(f"\n[!] Task 8 test script not found: {task8_script}")
        results["Task 8 (Filtering/Resampling)"] = None
    
    # Summary
    print("\n" + "="*80)
    print("FINAL SUMMARY")
    print("="*80)
    
    for suite_name, result in results.items():
        if result is None:
            status = "[SKIP] (Not found)"
        elif result:
            status = "[PASS]"
        else:
            status = "[FAIL]"
        print(f"{suite_name:40s} {status}")
    
    # Count results
    total_tested = sum(1 for v in results.values() if v is not None)
    passed = sum(1 for v in results.values() if v is True)
    skipped = sum(1 for v in results.values() if v is None)
    
    print(f"\n{'='*80}")
    print(f"TOTAL: {passed}/{total_tested} test suites passed ({skipped} skipped)")
    print("="*80)
    
    if passed == total_tested and total_tested > 0:
        print("\n*** ALL TEST SUITES PASSED! ***")
        print("\nYour implementation is complete and ready for demonstration.")
    elif passed > 0:
        print(f"\n[!] {total_tested - passed} test suite(s) failed.")
    else:
        print("\n[X] No tests passed. Please check the implementations.")
    
    return passed == total_tested


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
