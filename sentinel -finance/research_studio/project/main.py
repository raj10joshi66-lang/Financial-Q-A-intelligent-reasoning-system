"""Entry point that can run the Streamlit UI or the benchmark.

Usage:
    python main.py --benchmark   # runs benchmark.py
    python main.py --serve      # starts the Streamlit app (if desired)
"""
import argparse
import subprocess

from pathlib import Path

def run_benchmark():
    import benchmark
    benchmark.run_benchmark(dry_run=True)

def serve():
    # Launch streamlit app if available
    if Path('src/app.py').exists():
        subprocess.run(['streamlit', 'run', 'src/app.py'])
    else:
        print('No Streamlit app found at src/app.py')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--benchmark', action='store_true')
    parser.add_argument('--serve', action='store_true')
    args = parser.parse_args()

    if args.benchmark:
        run_benchmark()
    elif args.serve:
        serve()
    else:
        print('Run with --benchmark to execute benchmarks or --serve to launch the demo')
