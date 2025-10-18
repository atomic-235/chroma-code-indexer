# Chroma Code Indexer

A universal CLI tool for indexing codebases with ChromaDB semantic search. This tool can be installed and used in any project or directory to index and search through code files with powerful semantic search capabilities.

## Features

- **Universal**: Works with any codebase and file types
- **Semantic Search**: Uses ChromaDB for powerful semantic search capabilities
- **Flexible Patterns**: Support for custom file patterns and exclude patterns
- **Cross-platform**: Works on Linux, macOS, and Windows
- **Configurable**: Customizable collection names, database paths, and batch sizes
- **Installable**: Can be installed as a system-wide CLI tool

## Installation

### Method 1: Using pipx (Recommended - Isolated Installation)

This is the recommended approach as it installs the tool in an isolated environment without conflicting with your system Python:

```bash
# First install pipx if you don't have it
# On Ubuntu/Debian:
sudo apt install pipx

# On Arch Linux:
sudo pacman -S python-pipx

# On macOS with Homebrew:
brew install pipx

# On Windows with pip:
pip install pipx
pipx ensurepath

# Install Chroma Code Indexer using pipx
pipx install chroma-code-indexer

# The CLI will be available globally as: chroma-code-indexer
```

### Method 2: Direct Installation from Source

```bash
# Clone the repository
git clone https://github.com/atomic-235/chroma-code-indexer.git
cd chroma-code-indexer

# Install directly
pip install .

# Or install in development mode
pip install -e .
```

### Method 3: Using pip with --user flag

```bash
# From the project directory
pip install --user .
```

## Usage

### Basic Indexing

Index all Python files in the current directory:
```bash
chroma-code-indexer
```

### Custom File Patterns

Index multiple file types:
```bash
chroma-code-indexer --patterns "**/*.py" "**/*.js" "**/*.ts"
```

### Index Specific Directory

Index a specific project directory:
```bash
chroma-code-indexer --path /path/to/your/project
```

### Exclude Patterns

Exclude certain directories or files:
```bash
chroma-code-indexer --exclude "venv/*" ".git/*" "*__pycache__*" "*.log"
```

### Query the Index

Search for specific functionality:
```bash
chroma-code-indexer --query "function to calculate moving average"
```

### Advanced Query Options

Get more results with custom parameters:
```bash
chroma-code-indexer --query "database connection" --n-results 10 --collection my_project
```

## Command Line Options

```
usage: chroma-code-indexer [-h] [--path PATH] [--query QUERY] [--collection COLLECTION] [--db-path DB_PATH] [--patterns PATTERNS [PATTERNS ...]] [--exclude EXCLUDE [EXCLUDE ...]] [--batch-size BATCH_SIZE] [--no-clear] [--n-results N_RESULTS]

Chroma Code Indexer - Index codebases for semantic search with ChromaDB

options:
  -h, --help            show this help message and exit
  --path PATH           Base path to index (default: current directory)
  --query QUERY         Query the indexed codebase
  --collection COLLECTION
                        Collection name (default: codebase_index)
  --db-path DB_PATH     ChromaDB storage path (default: ./chroma_db)
  --patterns PATTERNS [PATTERNS ...]
                        File patterns to index (default: **/*.py)
  --exclude EXCLUDE [EXCLUDE ...]
                        Patterns to exclude from indexing
  --batch-size BATCH_SIZE
                        Batch size for indexing (default: 10)
  --no-clear            Don't clear existing documents before indexing
  --n-results N_RESULTS
                        Number of results to return for queries (default: 5)
```

## Examples

### Index Current Directory
```bash
# Index all Python files in current directory
chroma-code-indexer

# Index with custom file patterns
chroma-code-indexer --patterns "**/*.py" "**/*.js" "**/*.ts"
```

### Query Examples
```bash
# Find authentication-related code
chroma-code-indexer --query "user authentication and login functionality"

# Search for database operations
chroma-code-indexer --query "database connection and query execution"

# Find configuration files
chroma-code-indexer --query "configuration loading and parsing"
```

### Advanced Usage
```bash
# Index a large project with custom settings
chroma-code-indexer --path /path/to/large/project --patterns "**/*.py" --exclude "venv/*" ".git/*" --batch-size 20 --collection large_project

# Query with more results
chroma-code-indexer --query "API endpoint implementation" --n-results 15 --collection large_project
```

## Requirements

- Python 3.8 or higher
- chromadb >= 1.2.0

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
