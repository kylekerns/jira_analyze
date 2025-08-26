#!/usr/bin/env python3
"""
Example usage of the JIRA-OpenAI POC library.

This script demonstrates how to use the analyzer programmatically
instead of using the command-line interface.
"""

import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from jira_openai_poc.analyzer import JiraOpenAIAnalyzer
from jira_openai_poc.config import config


def main():
    """Example of programmatic usage."""
    print("JIRA-OpenAI POC - Example Usage")
    print("=" * 40)
    
    # Check configuration
    if not config.validate():
        print("❌ Configuration invalid. Please check your .env file.")
        return
    
    print(f"Project: {config.jira_project_key}")
    print(f"Max Issues: {config.max_issues_to_analyze}")
    print(f"OpenAI Model: {config.openai_model}")
    print()
    
    # Initialize analyzer
    analyzer = JiraOpenAIAnalyzer()
    
    if not analyzer.initialize():
        print("❌ Failed to initialize analyzer")
        return
    
    print("✅ Analyzer initialized successfully")
    
    # Run summary analysis
    print("\n🔍 Running summary analysis...")
    try:
        results = analyzer.run_analysis(analysis_type="summary")
        
        if results.get('status') == 'success':
            print("✅ Summary analysis completed!")
            
            # Print key metrics
            data_summary = results.get('data_summary', {})
            openai_analysis = results.get('openai_analysis', {})
            
            print(f"📊 Issues analyzed: {data_summary.get('issues_analyzed', 0)}")
            print(f"🤖 Tokens used: {openai_analysis.get('metadata', {}).get('tokens_used', 0)}")
            
            # Save results
            filename = analyzer.save_results(results, "example_summary_analysis.json")
            print(f"💾 Results saved to: {filename}")
            
        else:
            print(f"⚠️ Analysis failed: {results.get('message', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        return
    
    # Run pattern analysis
    print("\n🔍 Running pattern analysis...")
    try:
        results = analyzer.run_analysis(analysis_type="patterns")
        
        if results.get('status') == 'success':
            print("✅ Pattern analysis completed!")
            
            # Save results
            filename = analyzer.save_results(results, "example_pattern_analysis.json")
            print(f"💾 Results saved to: {filename}")
            
            # Print summary
            analyzer.print_summary(results)
            
        else:
            print(f"⚠️ Analysis failed: {results.get('message', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Error during pattern analysis: {e}")
        return
    
    print("\n🎉 Example completed successfully!")


if __name__ == "__main__":
    main()
