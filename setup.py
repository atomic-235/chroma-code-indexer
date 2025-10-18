#!/usr/bin/env python3
"""
Setup script for Chroma Code Indexer CLI tool.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="chroma-code-indexer",
    version="1.0.0",
    author="atomic-235",
    author_email="atomic-u-235@proton.me",
    description="A CLI tool for indexing codebases with ChromaDB semantic search",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/atomic-235/chroma-code-indexer",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Documentation",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Indexing",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=[
        "chromadb>=1.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "isort>=5.10.0",
            "flake8>=5.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "chroma-code-indexer=chroma_code_indexer.cli:main",
        ],
    },
    keywords=[
        "chromadb", "semantic-search", "code-indexing", "codebase", 
        "documentation", "cli", "search", "vector-database"
    ],
    project_urls={
        "Bug Reports": "https://github.com/atomic-235/chroma-code-indexer/issues",
        "Source": "https://github.com/atomic-235/chroma-code-indexer",
    },
)
