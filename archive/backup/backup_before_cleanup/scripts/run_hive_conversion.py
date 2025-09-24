#!/usr/bin/env python3
"""
Production script to convert all stock data to Hive partitions.
This script converts your 497 stock symbols from minute to 5-minute Hive partitioned data.
"""

import sys
from pathlib import Path
import argparse
import logging
from convert_to_hive_partitioned import HivePartitionConverter

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('production_hive_conversion.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def estimate_processing_time():
    """Estimate processing time based on file count and size."""
    # Try multiple possible paths for the data directory
    possible_paths = [
        Path('../data'),
        Path('data'),
        Path('./data'),
        Path('/Users/apple/Downloads/AlgoTrading/data')
    ]
    
    data_dir = None
    for path in possible_paths:
        if path.exists():
            data_dir = path
            break
    
    if data_dir is None:
        logger.error(f"Data directory not found. Tried: {[str(p) for p in possible_paths]}")
        return None
    
    files = list(data_dir.glob('*_minute.parquet'))
    logger.info(f"Found {len(files)} files to process")
    
    # Sample a few files to estimate size and processing time
    import pandas as pd
    import time
    
    sample_files = files[:3] if len(files) >= 3 else files
    total_size_mb = 0
    total_records = 0
    processing_times = []
    
    for file in sample_files:
        try:
            # Measure file size
            size_mb = file.stat().st_size / (1024 * 1024)
            total_size_mb += size_mb
            
            # Quick record count
            df = pd.read_parquet(file)
            total_records += len(df)
            
            logger.info(f"Sample: {file.name} - {len(df):,} records, {size_mb:.1f} MB")
            
        except Exception as e:
            logger.warning(f"Could not analyze {file}: {e}")
    
    if total_records > 0:
        avg_size_mb = total_size_mb / len(sample_files)
        avg_records = total_records / len(sample_files)
        
        # Estimate total
        estimated_total_size = avg_size_mb * len(files)
        estimated_total_records = avg_records * len(files)
        
        # Rough time estimates (based on test performance)
        estimated_minutes = len(files) * 0.5  # Conservative estimate
        
        logger.info(f"\n=== PROCESSING ESTIMATES ===")
        logger.info(f"Total files: {len(files)}")
        logger.info(f"Estimated total size: {estimated_total_size:.1f} MB")
        logger.info(f"Estimated total records: {estimated_total_records:,.0f}")
        logger.info(f"Estimated processing time: {estimated_minutes:.1f} minutes")
        logger.info(f"Compression ratio (1min->5min): ~20% records")
        logger.info(f"Expected output records: ~{estimated_total_records*0.2:,.0f}")
        
        return {
            'files': len(files),
            'estimated_size_mb': estimated_total_size,
            'estimated_records': estimated_total_records,
            'estimated_minutes': estimated_minutes
        }
    
    return None

def main():
    parser = argparse.ArgumentParser(
        description="Convert all stock minute data to Hive-partitioned 5-minute data",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Estimate processing requirements
  python3 run_hive_conversion.py --estimate-only
  
  # Run full conversion
  python3 run_hive_conversion.py --source-dir ../data --target-dir ../data_hive_5min
  
  # Test with limited files first
  python3 run_hive_conversion.py --limit-files 10
  
  # Clean existing data and start fresh
  python3 run_hive_conversion.py --clean
        """
    )
    
    parser.add_argument('--source-dir', default='data', 
                       help='Source directory with minute parquet files (default: data)')
    parser.add_argument('--target-dir', default='data_hive_5min',
                       help='Target directory for Hive partitions (default: data_hive_5min)')
    parser.add_argument('--compression', default='snappy', 
                       choices=['snappy', 'gzip', 'brotli', 'lz4'],
                       help='Parquet compression method (default: snappy)')
    parser.add_argument('--max-workers', type=int,
                       help='Maximum parallel workers (default: auto-detect)')
    parser.add_argument('--limit-files', type=int,
                       help='Limit number of files for testing (default: process all)')
    parser.add_argument('--clean', action='store_true',
                       help='Clean target directory before processing')
    parser.add_argument('--estimate-only', action='store_true',
                       help='Only show processing estimates, don\'t run conversion')
    parser.add_argument('--resume', action='store_true',
                       help='Resume conversion, skip files that already exist')
    
    args = parser.parse_args()
    
    # Show estimates
    logger.info("Analyzing source data...")
    estimates = estimate_processing_time()
    
    if args.estimate_only:
        logger.info("Estimation complete. Use --help for conversion options.")
        return 0
    
    if estimates and not args.limit_files:
        # Ask for confirmation for large datasets
        if estimates['files'] > 50:
            response = input(f"\nReady to process {estimates['files']} files? This will take approximately {estimates['estimated_minutes']:.1f} minutes. Continue? (y/N): ")
            if response.lower() != 'y':
                logger.info("Conversion cancelled by user")
                return 0
    
    # Initialize and run converter
    try:
        logger.info("Starting Hive partition conversion...")
        
        converter = HivePartitionConverter(
            source_dir=args.source_dir,
            target_dir=args.target_dir,
            compression=args.compression,
            max_workers=args.max_workers
        )
        
        # Clean if requested
        if args.clean and Path(args.target_dir).exists():
            import shutil
            logger.info(f"Cleaning target directory: {args.target_dir}")
            shutil.rmtree(args.target_dir)
            Path(args.target_dir).mkdir(parents=True, exist_ok=True)
        
        # Run conversion
        converter.process_all_files(limit_files=args.limit_files)
        
        # Generate summary
        summary = converter.generate_summary_report()
        print(summary)
        
        # Analyze output
        analysis = converter.analyze_output_structure()
        print(f"\n=== FINAL OUTPUT ANALYSIS ===")
        print(f"Years: {analysis['years']}")
        print(f"Unique symbols: {len(analysis['symbols'])}")
        print(f"Date range: {min(analysis['dates']) if analysis['dates'] else 'N/A'} to {max(analysis['dates']) if analysis['dates'] else 'N/A'}")
        print(f"Total partitions: {analysis['total_partitions']:,}")
        print(f"Total size: {analysis['total_size_mb']:.1f} MB")
        print(f"Average size per partition: {analysis['total_size_mb']/analysis['total_partitions']:.3f} MB" if analysis['total_partitions'] > 0 else "N/A")
        
        # Save results
        results_file = Path('hive_conversion_results.txt')
        with open(results_file, 'w') as f:
            f.write(summary)
            f.write(f"\n\nFinal Analysis:\n{analysis}")
        
        logger.info(f"Conversion completed! Results saved to {results_file}")
        
        # Show sample query examples
        print(f"\n=== USAGE EXAMPLES ===")
        print(f"# Read all data for a specific symbol:")
        print(f"df = pd.read_parquet('{args.target_dir}/year=*/month=*/date=*/symbol=RELIANCE')")
        print(f"\n# Read data for specific date range:")
        print(f"df = pd.read_parquet('{args.target_dir}/year=2024/month=*/date=*')")
        print(f"\n# Read all data (be careful with memory):")
        print(f"df = pd.read_parquet('{args.target_dir}')")
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("Conversion interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())