#!/usr/bin/env python3
"""
JIRA-OpenAI Integration POC - Main Script

This script demonstrates integration between JIRA and OpenAI APIs
for automated analysis of project data.

Usage:
    python main.py [--analysis-type summary|patterns] [--save-results] [--output filename.json]

Examples:
    python main.py                                    # Run summary analysis
    python main.py --analysis-type patterns          # Run pattern analysis
    python main.py --save-results                    # Save results to file
    python main.py --output my_analysis.json         # Save to specific file
"""

import argparse
import logging
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from jira_openai_poc.analyzer import JiraOpenAIAnalyzer
from jira_openai_poc.config import config


def setup_logging(level: str = "INFO") -> None:
    """Set up logging configuration."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('jira_openai_poc.log')
        ]
    )


def main():
    """Main function to run the JIRA-OpenAI analysis."""
    parser = argparse.ArgumentParser(
        description="JIRA-OpenAI Integration POC",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        '--analysis-type',
        choices=['summary', 'patterns'],
        default='summary',
        help='Type of analysis to perform (default: summary)'
    )
    
    parser.add_argument(
        '--save-results',
        action='store_true',
        help='Save results to a JSON file'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Output filename for results (implies --save-results)'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Set logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--config-check',
        action='store_true',
        help='Check configuration and exit'
    )
    
    args = parser.parse_args()
    
    # Set up logging
    setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    # Check if .env file exists
    env_file = Path('.env')
    if not env_file.exists():
        print("❌ .env file not found!")
        print("Please copy .env.template to .env and fill in your credentials:")
        print("  cp .env.template .env")
        print("  # Edit .env with your JIRA and OpenAI credentials")
        return 1
    
    # Configuration check
    if args.config_check:
        print("Configuration Check:")
        print(config)
        if config.validate():
            print("✅ Configuration is valid!")
            return 0
        else:
            print("❌ Configuration is invalid!")
            return 1
    
    # Initialize analyzer
    analyzer = JiraOpenAIAnalyzer()
    
    print("🚀 Starting JIRA-OpenAI Analysis POC")
    print(f"Analysis Type: {args.analysis_type}")
    print(f"Project: {config.jira_project_key}")
    print(f"Max Issues: {config.max_issues_to_analyze}")
    print("-" * 50)
    
    # Initialize clients
    if not analyzer.initialize():
        logger.error("Failed to initialize analyzer")
        print("❌ Failed to initialize. Please check your configuration and credentials.")
        return 1
    
    try:
        # Run analysis
        results = analyzer.run_analysis(analysis_type=args.analysis_type)
        
        # Print summary
        analyzer.print_summary(results)
        
        # Save results if requested
        if args.save_results or args.output:
            filename = args.output if args.output else None
            saved_file = analyzer.save_results(results, filename)
            print(f"\n💾 Results saved to: {saved_file}")
        
        if results.get('status') == 'success':
            print("\n✅ Analysis completed successfully!")
            return 0
        else:
            print(f"\n⚠️  Analysis completed with status: {results.get('status')}")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Analysis interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\n❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
