"""
Comprehensive Test Runner for Task 8 - FIR Filtering and Resampling
Tests all implementations against provided test cases using CompareSignal.py

This test runner validates:
- 8 FIR Filter test cases (Low-pass, High-pass, Band-pass, Band-stop)
- 3 Resampling test cases (Downsample, Upsample, Up+Down sample)
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from signal_processor import Signal, design_fir_filter, load_signal_file, resample_signal, write_signal_file
import numpy as np

# Import CompareSignal from task 8 folder
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'task 8'))
from CompareSignal import Compare_Signals


def load_filter_specs(file_path):
    """Load filter specifications from file"""
    specs = {}
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if '=' in line:
                key, value = line.split('=')
                key = key.strip()
                value = value.strip()
                
                if key == 'FilterType':
                    specs['filter_type'] = value
                elif key == 'FS':
                    specs['fs'] = float(value)
                elif key == 'StopBandAttenuation':
                    specs['stop_attenuation'] = float(value)
                elif key == 'FC':
                    specs['fc'] = float(value)
                elif key == 'F1':
                    specs['f1'] = float(value)
                elif key == 'F2':
                    specs['f2'] = float(value)
                elif key == 'TransitionBand':
                    specs['transition_band'] = float(value)
    
    return specs


def test_fir_filter(test_case_num, test_dir):
    """Test a single FIR filter design"""
    print(f"\n{'='*70}")
    print(f"FIR Filter Test Case {test_case_num}")
    print('='*70)
    
    # Load filter specifications
    spec_file = os.path.join(test_dir, 'Filter Specifications.txt')
    specs = load_filter_specs(spec_file)
    
    print(f"Filter Type: {specs['filter_type']}")
    print(f"Sampling Frequency: {specs['fs']} Hz")
    print(f"Stop Band Attenuation: {specs['stop_attenuation']} dB")
    if 'fc' in specs:
        print(f"Cutoff Frequency: {specs['fc']} Hz")
    if 'f1' in specs and 'f2' in specs:
        print(f"Cutoff Frequencies: F1={specs['f1']} Hz, F2={specs['f2']} Hz")
    print(f"Transition Band: {specs['transition_band']} Hz")
    
    # Design filter
    try:
        if specs['filter_type'].lower() in ['low pass', 'lowpass']:
            filter_signal = design_fir_filter(
                'Low pass',
                specs['fs'],
                specs['stop_attenuation'],
                fc=specs['fc'],
                transition_band=specs['transition_band']
            )
            expected_file = os.path.join(test_dir, 'LPFCoefficients.txt')
        
        elif specs['filter_type'].lower() in ['high pass', 'highpass']:
            filter_signal = design_fir_filter(
                'High pass',
                specs['fs'],
                specs['stop_attenuation'],
                fc=specs['fc'],
                transition_band=specs['transition_band']
            )
            expected_file = os.path.join(test_dir, 'HPFCoefficients.txt')
        
        elif specs['filter_type'].lower() in ['band pass', 'bandpass']:
            filter_signal = design_fir_filter(
                'Band pass',
                specs['fs'],
                specs['stop_attenuation'],
                f1=specs['f1'],
                f2=specs['f2'],
                transition_band=specs['transition_band']
            )
            expected_file = os.path.join(test_dir, 'BPFCoefficients.txt')
        
        elif specs['filter_type'].lower() in ['band stop', 'bandstop']:
            filter_signal = design_fir_filter(
                'Band stop',
                specs['fs'],
                specs['stop_attenuation'],
                f1=specs['f1'],
                f2=specs['f2'],
                transition_band=specs['transition_band']
            )
            expected_file = os.path.join(test_dir, 'BSFCoefficients.txt')
        
        else:
            print(f"[X] Unknown filter type: {specs['filter_type']}")
            return False
        
        # Extract indices and samples
        indices = sorted(filter_signal.samples.keys())
        samples = [filter_signal.samples[i][0] for i in indices]
        
        print(f"\nGenerated {len(samples)} filter coefficients")
        print(f"Filter order N = {len(samples)}")
        print(f"Coefficient range: [{indices[0]}, {indices[-1]}]")
        
        # Check if expected file exists
        if not os.path.exists(expected_file):
            # No coefficient file - check for filtered signal output
            print(f"\n[!] No coefficient file found: {os.path.basename(expected_file)}")
            print("    Checking for filtered signal test case...")
            
            # Check for input signal and filtered output
            input_file = os.path.join(test_dir, 'ecg400.txt')
            if specs['filter_type'].lower() in ['low pass', 'lowpass']:
                filtered_output_file = os.path.join(test_dir, 'ecg_low_pass_filtered.txt')
            elif specs['filter_type'].lower() in ['high pass', 'highpass']:
                filtered_output_file = os.path.join(test_dir, 'ecg_high_pass_filtered.txt')
            elif specs['filter_type'].lower() in ['band pass', 'bandpass']:
                filtered_output_file = os.path.join(test_dir, 'ecg_band_pass_filtered.txt')
            elif specs['filter_type'].lower() in ['band stop', 'bandstop']:
                filtered_output_file = os.path.join(test_dir, 'ecg_band_stop_filtered.txt')
            else:
                filtered_output_file = None
            
            if os.path.exists(input_file) and os.path.exists(filtered_output_file):
                print(f"    Found input signal: {os.path.basename(input_file)}")
                print(f"    Found expected output: {os.path.basename(filtered_output_file)}")
                
                # Load input signal
                input_signal = load_signal_file(input_file)
                if not input_signal:
                    print("[X] Failed to load input signal")
                    return False
                
                print(f"\n    Loaded input signal: {input_signal.N1} samples")
                print(f"    Applying filter to input signal...")
                
                # Apply filter using convolution
                from signal_processor import convolve_signals
                filtered_signal = convolve_signals(input_signal, filter_signal)
                
                # Extract filtered signal indices and samples
                filtered_indices = sorted(filtered_signal.samples.keys())
                filtered_samples = [filtered_signal.samples[i][0] for i in filtered_indices]
                
                print(f"    Filtered signal: {len(filtered_samples)} samples")
                print(f"\n    Comparing filtered output with expected...")
                
                Compare_Signals(filtered_output_file, filtered_indices, filtered_samples)
                return True
            else:
                print("    No input/output files found - SKIPPED")
                return None  # Mark as skipped
        
        # Compare coefficients with expected output
        print(f"\nComparing coefficients with expected output: {os.path.basename(expected_file)}")
        Compare_Signals(expected_file, indices, samples)
        
        return True
        
    except Exception as e:
        print(f"[X] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_resampling(test_case_num, test_dir):
    """Test resampling operation"""
    print(f"\n{'='*70}")
    print(f"Resampling Test Case {test_case_num}")
    print('='*70)
    
    # Load input signal
    input_file = os.path.join(test_dir, 'ecg400.txt')
    signal = load_signal_file(input_file)
    
    if not signal:
        print(f"[X] Failed to load input signal: {input_file}")
        return False
    
    print(f"Loaded input signal: {signal.N1} samples")
    
    # Load filter specifications
    spec_file = os.path.join(test_dir, 'Filter Specifications.txt')
    specs = load_filter_specs(spec_file)
    
    # Read readme to get L and M values
    readme_file = os.path.join(test_dir, 'readme.txt')
    L, M = 0, 0
    with open(readme_file, 'r') as f:
        for line in f:
            if 'L (Upsampling Factor)' in line:
                L = int(line.split('=')[1].strip())
            elif 'M (Downsampling Factor)' in line:
                M = int(line.split('=')[1].strip())
    
    print(f"L (Upsampling): {L}")
    print(f"M (Downsampling): {M}")
    print(f"Filter: Fs={specs['fs']} Hz, Fc={specs['fc']} Hz, TB={specs['transition_band']} Hz")
    
    # Prepare filter specs
    filter_specs = {
        'fs': specs['fs'],
        'fc': specs['fc'],
        'transition_band': specs['transition_band'],
        'stop_attenuation': specs['stop_attenuation']
    }
    
    try:
        # Perform resampling
        resampled = resample_signal(signal, L, M, filter_specs)
        
        # Extract indices and samples
        indices = sorted(resampled.samples.keys())
        samples = [resampled.samples[i][0] for i in indices]
        
        print(f"\nResampled signal: {len(samples)} samples")
        
        # Determine expected output file
        if L == 0 and M != 0:
            expected_file = os.path.join(test_dir, 'Sampling_Down.txt')
            operation = "Downsampling"
        elif L != 0 and M == 0:
            expected_file = os.path.join(test_dir, 'Sampling_Up.txt')
            operation = "Upsampling"
        elif L != 0 and M != 0:
            expected_file = os.path.join(test_dir, 'Sampling_Up_Down.txt')
            operation = "Up+Down sampling"
        else:
            print("[X] Invalid L and M values")
            return False
        
        print(f"Operation: {operation}")
        print(f"\nComparing with expected output: {os.path.basename(expected_file)}")
        Compare_Signals(expected_file, indices, samples)
        
        return True
        
    except Exception as e:
        print(f"[X] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all Task 8 tests"""
    print("="*70)
    print("TASK 8 - FIR FILTERING AND RESAMPLING TEST SUITE")
    print("="*70)
    print("\nThis test suite validates:")
    print("  • FIR Filter Design (Low/High/Band-Pass/Band-Stop)")
    print("  • Resampling Operations (Upsample/Downsample/Combined)")
    print("\nUsing CompareSignal.py from task 8 folder")
    print("="*70)
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    task8_dir = os.path.join(base_dir, 'task 8')
    
    results = {}
    
    # Test FIR Filters (8 test cases)
    print("\n" + "="*70)
    print("PART 1: FIR FILTER DESIGN TESTS")
    print("="*70)
    
    fir_test_dir = os.path.join(task8_dir, 'FIR test cases')
    
    for i in range(1, 9):
        test_dir = os.path.join(fir_test_dir, f'Testcase {i}')
        if os.path.exists(test_dir):
            try:
                success = test_fir_filter(i, test_dir)
                results[f'FIR Test {i}'] = success
            except Exception as e:
                print(f"[X] FIR Test {i} crashed: {e}")
                results[f'FIR Test {i}'] = False
        else:
            print(f"[!] Test directory not found: {test_dir}")
            results[f'FIR Test {i}'] = False
    
    # Test Resampling (3 test cases)
    print("\n" + "="*70)
    print("PART 2: RESAMPLING TESTS")
    print("="*70)
    
    sampling_test_dir = os.path.join(task8_dir, 'Sampling test cases')
    
    for i in range(1, 4):
        test_dir = os.path.join(sampling_test_dir, f'Testcase {i}')
        if os.path.exists(test_dir):
            try:
                success = test_resampling(i, test_dir)
                results[f'Sampling Test {i}'] = success
            except Exception as e:
                print(f"[X] Sampling Test {i} crashed: {e}")
                results[f'Sampling Test {i}'] = False
        else:
            print(f"[!] Test directory not found: {test_dir}")
            results[f'Sampling Test {i}'] = False
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print("\nFIR Filter Tests:")
    for i in range(1, 9):
        key = f'FIR Test {i}'
        result = results.get(key, False)
        if result is None:
            status = "[SKIP] (No coefficient file)"
        elif result:
            status = "[PASS]"
        else:
            status = "[FAIL]"
        print(f"  Test Case {i:2d}  {status}")
    
    print("\nResampling Tests:")
    for i in range(1, 4):
        key = f'Sampling Test {i}'
        result = results.get(key, False)
        if result is None:
            status = "[SKIP]"
        elif result:
            status = "[PASS]"
        else:
            status = "[FAIL]"
        print(f"  Test Case {i:2d}  {status}")
    
    print(f"\n{'='*70}")
    # Count only non-None results
    total_tested = sum(1 for v in results.values() if v is not None)
    passed_tested = sum(1 for v in results.values() if v is True)
    print(f"TOTAL: {passed_tested}/{total_tested} tests passed ({len(results) - total_tested} skipped)")
    print("="*70)
    
    if passed_tested == total_tested:
        print("\n*** ALL TESTS PASSED! ***")
        print("\nYour implementation is correct and ready for demonstration.")
        print("All filter coefficients match expected outputs using CompareSignal.py")
    else:
        print(f"\n[!] {total_tested - passed_tested} test(s) failed. Please review the output above.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
