# JIRA-OpenAI Integration POC

A proof of concept demonstrating integration between JIRA and OpenAI APIs for automated analysis of project data. This tool fetches issues from a JIRA project and uses OpenAI's GPT models to provide intelligent insights and analysis.

## Features

- 🔗 **JIRA Integration**: Fetch project information, issues, comments, and metadata
- 🤖 **OpenAI Analysis**: Intelligent analysis using GPT-3.5-turbo or GPT-4
- 📊 **Multiple Analysis Types**: Project summary and pattern analysis
- 💾 **Export Results**: Save analysis results to JSON files
- 🛡️ **Error Handling**: Robust error handling and logging
- ⚙️ **Configurable**: Easy configuration via environment variables

## Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- JIRA account with API access
- OpenAI API key

### 2. Installation

```bash
# Clone or download the project
cd jira-openai-poc

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy the environment template
cp .env.template .env

# Edit .env with your credentials
nano .env  # or use your preferred editor
```

Fill in your credentials in the `.env` file:

```env
# JIRA Configuration
JIRA_SERVER=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-jira-api-token
JIRA_PROJECT_KEY=YOUR_PROJECT_KEY

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-3.5-turbo

# Optional Configuration
MAX_ISSUES_TO_ANALYZE=10
ANALYSIS_TYPE=summary
```

### 4. Run Analysis

```bash
# Basic usage - run summary analysis
python main.py

# Run pattern analysis
python main.py --analysis-type patterns

# Save results to file
python main.py --save-results

# Save to specific file
python main.py --output my_analysis.json

# Check configuration
python main.py --config-check
```

## Getting API Credentials

### JIRA API Token

1. Go to [Atlassian Account Settings](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Click "Create API token"
3. Give it a label (e.g., "OpenAI Integration")
4. Copy the generated token

### OpenAI API Key

1. Go to [OpenAI API Keys](https://platform.openai.com/api-keys)
2. Click "Create new secret key"
3. Give it a name and copy the key
4. Make sure you have credits in your OpenAI account

## Analysis Types

### Summary Analysis
Provides a comprehensive overview of the project including:
- Overall project health assessment
- Issue distribution by status, priority, and type
- Potential bottlenecks and concerns
- Recommendations for improvement
- Key trends and patterns

### Pattern Analysis
Focuses on identifying patterns and trends:
- Workflow bottlenecks
- Priority management patterns
- Workload distribution
- Issue type trends
- Process improvement recommendations

## Example Output

```
================================================================================
JIRA-OPENAI ANALYSIS RESULTS
================================================================================

Project: My Project (PROJ)
Lead: John Doe
URL: https://mycompany.atlassian.net/browse/PROJ

Data Summary:
  - Issues Analyzed: 10
  - Analysis Type: summary

OpenAI Analysis:
  - Model Used: gpt-3.5-turbo
  - Tokens Used: 1247

Analysis Results:
----------------------------------------
## Overall Project Health Assessment

The project shows healthy activity with 10 recent issues spanning various priorities and types. The distribution indicates active development with a good mix of bugs, features, and improvements.

## Issue Distribution Analysis

**By Status:**
- In Progress: 4 issues (40%)
- To Do: 3 issues (30%)
- Done: 3 issues (30%)

**By Priority:**
- High: 2 issues (20%)
- Medium: 5 issues (50%)
- Low: 3 issues (30%)

## Key Recommendations

1. Consider reviewing the 4 in-progress issues to prevent bottlenecks
2. The high-priority items should be monitored closely
3. Good balance of issue types suggests healthy project maintenance

================================================================================
```

## Project Structure

```
jira-openai-poc/
├── src/
│   └── jira_openai_poc/
│       ├── __init__.py
│       ├── config.py          # Configuration management
│       ├── jira_client.py     # JIRA API integration
│       ├── openai_client.py   # OpenAI API integration
│       └── analyzer.py        # Main analysis orchestration
├── main.py                    # Main script
├── requirements.txt           # Python dependencies
├── setup.py                   # Package setup
├── .env.template             # Environment variables template
└── README.md                 # This file
```

## Troubleshooting

### Common Issues

1. **"Failed to connect to JIRA"**
   - Check your JIRA server URL (should include https://)
   - Verify your email and API token
   - Ensure your account has access to the project

2. **"OpenAI API Error"**
   - Verify your OpenAI API key
   - Check your OpenAI account has sufficient credits
   - Try using gpt-3.5-turbo instead of gpt-4 (cheaper)

3. **"No issues found"**
   - Check the project key is correct
   - Verify you have permission to view issues in the project
   - Try increasing MAX_ISSUES_TO_ANALYZE

### Debug Mode

Run with debug logging to see detailed information:

```bash
python main.py --log-level DEBUG
```

## Customization

### Adding New Analysis Types

1. Add new methods to `OpenAIClient` class
2. Update the `run_analysis` method in `JiraOpenAIAnalyzer`
3. Add the new type to the command-line arguments

### Modifying Prompts

Edit the prompt creation methods in `openai_client.py`:
- `_create_analysis_prompt()` for summary analysis
- `_create_pattern_analysis_prompt()` for pattern analysis

## License

This is a proof of concept project. Use and modify as needed for your requirements.

## Support

This is a demonstration project. For production use, consider:
- Adding comprehensive error handling
- Implementing rate limiting for API calls
- Adding data validation and sanitization
- Implementing caching for JIRA data
- Adding unit tests
