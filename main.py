#!/usr/bin/env python3
"""
Windows System Audit and Repair Tool
Comprehensive system assessment and automated repair functionality
"""

import sys
import os
import argparse
import logging
from datetime import datetime
from pathlib import Path

# Add modules to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.auditor import SystemAuditor
from modules.repairer import SystemRepairer
from modules.reporter import ReportGenerator
from modules.gui import AuditGUI

def setup_logging():
    """Configure logging for the application"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / f"system_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def run_cli_audit(args):
    """Run command line interface audit"""
    logger = setup_logging()
    logger.info("Starting Windows System Audit and Repair Tool")
    
    try:
        # Initialize auditor
        auditor = SystemAuditor()
        
        # Run comprehensive audit
        logger.info("Performing system audit...")
        audit_results = auditor.run_full_audit()
        
        # Generate report
        reporter = ReportGenerator()
        report_path = reporter.generate_report(audit_results, args.output)
        logger.info(f"Report generated: {report_path}")
        
        # Repair if requested
        if args.repair:
            logger.info("Starting automated repairs...")
            repairer = SystemRepairer()
            repair_results = repairer.repair_issues(audit_results)
            
            # Generate post-repair report
            repair_report_path = reporter.generate_repair_report(repair_results, args.output)
            logger.info(f"Repair report generated: {repair_report_path}")
        
        logger.info("System audit completed successfully")
        return 0
        
    except Exception as e:
        logger.error(f"Audit failed: {str(e)}")
        return 1

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Windows System Audit and Repair Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          # Run GUI mode
  python main.py --audit                  # Run audit only (CLI)
  python main.py --audit --repair         # Run audit and repair (CLI)
  python main.py --audit --output ./reports  # Custom output directory
        """
    )
    
    parser.add_argument('--audit', action='store_true', 
                       help='Run system audit in command line mode')
    parser.add_argument('--repair', action='store_true',
                       help='Run automated repairs after audit')
    parser.add_argument('--output', type=str, default='./reports',
                       help='Output directory for reports (default: ./reports)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    Path(args.output).mkdir(parents=True, exist_ok=True)
    
    # Run GUI mode by default or if no audit flag
    if not args.audit:
        try:
            app = AuditGUI()
            app.run()
        except Exception as e:
            print(f"GUI failed to start: {e}")
            print("Falling back to CLI mode...")
            args.audit = True
    
    # Run CLI mode
    if args.audit:
        return run_cli_audit(args)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
