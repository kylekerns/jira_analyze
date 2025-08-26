from setuptools import setup, find_packages

setup(
    name="jira-openai-poc",
    version="1.0.0",
    description="A proof of concept integrating JIRA with OpenAI for data analysis",
    author="Developer",
    packages=find_packages(),
    install_requires=[
        "jira==3.5.2",
        "openai==1.3.7",
        "python-dotenv==1.0.0",
        "requests==2.31.0",
    ],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
