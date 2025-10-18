#!/usr/bin/env python3
"""
Chroma Code Indexer CLI Tool
A standalone CLI tool for indexing codebases with ChromaDB semantic search.
"""

import os
import sys
from pathlib import Path
import argparse
import logging
from typing import List, Optional
import re

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_chromadb_availability():
    """Check if chromadb is available and provide installation instructions if not."""
    try:
        import chromadb
        return True
    except ImportError:
        logger.error("chromadb not found. Please install it with: pip install chromadb")
        return False

def get_files_by_pattern(base_path: Path, patterns: List[str], exclude_patterns: Optional[List[str]] = None) -> List[Path]:
    """Get files matching patterns in the codebase."""
    files = []
    
    # Compile exclude patterns
    exclude_regexes = []
    if exclude_patterns:
        for pattern in exclude_patterns:
            try:
                exclude_regexes.append(re.compile(pattern))
            except re.error as e:
                logger.warning(f"Invalid exclude pattern '{pattern}': {e}")
    
    def should_exclude(file_path: Path) -> bool:
        """Check if file should be excluded based on exclude patterns."""
        if not exclude_regexes:
            return False
        try:
            relative_path = str(file_path.relative_to(base_path))
            return any(regex.search(relative_path) for regex in exclude_regexes)
        except ValueError:
            # File is not relative to base_path, exclude it
            return True
    
    # Process each pattern
    for pattern in patterns:
        if pattern == "**/*.py":
            # Special case for recursive Python files
            for py_file in base_path.glob("**/*.py"):
                if py_file.is_file() and not should_exclude(py_file):
                    files.append(py_file)
        elif pattern.startswith("**/"):
            # Recursive pattern
            suffix = pattern[3:]  # Remove "**/"
            for file_path in base_path.glob(f"**/{suffix}"):
                if file_path.is_file() and not should_exclude(file_path):
                    files.append(file_path)
        elif "*" in pattern:
            # Glob pattern
            for file_path in base_path.glob(pattern):
                if file_path.is_file() and not should_exclude(file_path):
                    files.append(file_path)
        else:
            # Direct file or directory path
            path_obj = base_path / pattern
            if path_obj.exists():
                if path_obj.is_file() and not should_exclude(path_obj):
                    files.append(path_obj)
                elif path_obj.is_dir():
                    for file_path in path_obj.rglob("*"):
                        if file_path.is_file() and not should_exclude(file_path):
                            files.append(file_path)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_files = []
    for file_path in files:
        if file_path not in seen:
            seen.add(file_path)
            unique_files.append(file_path)
    
    return unique_files

def read_file_content(file_path: Path) -> str:
    """Read file content safely with multiple encoding attempts."""
    encodings = ['utf-8', 'latin-1', 'cp1252']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
        except Exception as e:
            logger.warning(f"Could not read {file_path} with {encoding}: {e}")
            break
    
    logger.warning(f"Failed to read {file_path} with any encoding")
    return ""

def get_default_db_path() -> str:
    """Get the default ChromaDB path."""
    return f"/home/{os.environ.get('USER', 'user')}/mcp/chroma"

def index_codebase(
    base_path: Path,
    collection_name: str = "codebase_index",
    db_path: Optional[str] = None,
    file_patterns: Optional[List[str]] = None,
    exclude_patterns: Optional[List[str]] = None,
    batch_size: int = 10,
    clear_existing: bool = True
):
    """Index files into ChromaDB."""
    
    # Set default exclude patterns for common build/dependency directories
    default_exclude_patterns = [
        "node_modules/*",
        "venv/*",
        ".venv/*",
        "__pycache__/*",
        "*.pyc",
        "*.pyo",
        "*.pyd",
        ".git/*",
        ".svn/*",
        ".hg/*",
        ".bzr/*",
        "build/*",
        "dist/*",
        "*.egg-info/*",
        "coverage.xml",
        ".coverage*",
        "htmlcov/*",
        "pytest_cache/*",
        ".mypy_cache/*",
        ".pytest_cache/*",
        ".tox/*",
        ".nox/*",
        ".eggs/*",
        "*.egg/*",
        "sdist/*",
        "wheel/*",
        ".DS_Store",
        "Thumbs.db",
        "*.log",
        "*.tmp",
        "*.temp",
        ".idea/*",
        ".vscode/*",
        ".vs/*"
    ]
    
    if exclude_patterns is None:
        exclude_patterns = default_exclude_patterns
    
    if not check_chromadb_availability():
        return False
    
    import chromadb
    
    # Use default path if not provided
    actual_db_path = db_path or get_default_db_path()
    
    try:
        # Initialize Chroma client
        client = chromadb.PersistentClient(path=actual_db_path)
        logger.info(f"Initialized ChromaDB client at {actual_db_path}")
    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB client: {e}")
        return False
    
    # Create or get collection
    try:
        collection = client.get_collection(name=collection_name)
        logger.info(f"Collection '{collection_name}' already exists with {collection.count()} documents")
        
        if clear_existing:
            # Get all existing document IDs and clear them
            try:
                existing_count = collection.count()
                if existing_count > 0:
                    # Get all IDs in batches to avoid memory issues
                    all_ids = []
                    offset = 0
                    while True:
                        batch = collection.get(limit=batch_size, offset=offset, include=[])
                        batch_ids = batch.get('ids', [])
                        if not batch_ids:
                            break
                        all_ids.extend(batch_ids)
                        offset += batch_size
                        if len(batch_ids) < batch_size:
                            break
                    
                    if all_ids:
                        collection.delete(ids=all_ids)
                        logger.info(f"Cleared {len(all_ids)} existing documents")
            except Exception as e:
                logger.warning(f"Could not clear existing documents: {e}")
    except Exception as e:
        # Collection doesn't exist, create it
        try:
            collection = client.create_collection(name=collection_name)
            logger.info(f"Created new collection '{collection_name}'")
        except Exception as create_e:
            logger.error(f"Failed to create collection '{collection_name}': {create_e}")
            return False
    
    # Set default file patterns if none provided
    if file_patterns is None:
        file_patterns = ["**/*.py"]
    
    # Get files
    files: List[Path] = get_files_by_pattern(base_path, file_patterns, exclude_patterns)
    logger.info(f"Found {len(files)} files to index")
    
    if not files:
        logger.warning("No files found to index")
        return True
    
    # Index files in batches
    documents = []
    ids = []
    metadatas = []
    
    indexed_count = 0
    
    for i, file_path in enumerate(files):
        content = read_file_content(file_path)
        if content:
            try:
                relative_path = str(file_path.relative_to(base_path))
            except ValueError:
                # File is not relative to base_path, use absolute path
                relative_path = str(file_path)
            
            documents.append(content)
            ids.append(f"file_{i}")
            metadatas.append({
                "file_path": relative_path,
                "file_name": file_path.name,
                "file_size": len(content),
                "absolute_path": str(file_path)
            })
            
            # Process in batches
            if len(documents) >= batch_size:
                try:
                    collection.add(
                        documents=documents,
                        ids=ids,
                        metadatas=metadatas
                    )
                    indexed_count += len(documents)
                    logger.info(f"Indexed batch of {len(documents)} files (total: {indexed_count})")
                    documents = []
                    ids = []
                    metadatas = []
                except Exception as e:
                    logger.error(f"Error indexing batch: {e}")
    
    # Index remaining files
    if documents:
        try:
            collection.add(
                documents=documents,
                ids=ids,
                metadatas=metadatas
            )
            indexed_count += len(documents)
            logger.info(f"Indexed final batch of {len(documents)} files (total: {indexed_count})")
        except Exception as e:
            logger.error(f"Error indexing final batch: {e}")
    
    final_count = collection.count()
    logger.info(f"Indexing complete! Total documents in collection: {final_count}")
    return True

def query_codebase(
    collection_name: str = "codebase_index",
    db_path: Optional[str] = None,
    query_text: str = "",
    n_results: int = 5
):
    """Query the indexed codebase."""
    
    # Set default db_path if not provided
    if db_path is None:
        db_path = get_default_db_path()
    
    if not check_chromadb_availability():
        return False
    
    if not query_text:
        logger.error("No query text provided")
        return False
    
    import chromadb
    
    # Use default path if not provided
    actual_db_path = db_path or get_default_db_path()
    
    try:
        # Initialize Chroma client
        client = chromadb.PersistentClient(path=actual_db_path)
        
        collection = client.get_collection(name=collection_name)
    except Exception as e:
        logger.error(f"Collection '{collection_name}' not found at {actual_db_path}: {e}")
        return False
    
    # Perform query
    try:
        results = collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
    except Exception as e:
        logger.error(f"Error querying collection: {e}")
        return False
    
    logger.info(f"Query results for: '{query_text}'")
    if results and results.get('documents') and results['documents'] and results['documents'][0]:
        documents = results['documents'][0]
        metadatas = results['metadatas'][0] if results.get('metadatas') and results['metadatas'] else []
        distances = results['distances'][0] if results.get('distances') and results['distances'] else []
        
        if documents:
            for i, (doc, metadata, distance) in enumerate(zip(documents, metadatas, distances)):
                logger.info(f"\n--- Result {i+1} ---")
                logger.info(f"File: {metadata.get('file_path', 'Unknown')}")
                logger.info(f"Distance: {distance}")
                # Show first 300 characters with better context
                preview = doc[:300].strip()
                if len(doc) > 300:
                    preview += "..."
                logger.info(f"Preview: {preview}")
        
        return True
    else:
        logger.info("No results found")
        return True

def main():
    parser = argparse.ArgumentParser(
        description="Chroma Code Indexer - Index codebases for semantic search with ChromaDB",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Index current directory Python files
  chroma-code-indexer
  
  # Index with custom patterns
  chroma-code-indexer --patterns "**/*.py" "**/*.js" "**/*.ts"
  
  # Index specific directory
  chroma-code-indexer --path /path/to/project
  
  # Query the index
  chroma-code-indexer --query "function to calculate moving average"
  
  # Query with custom parameters
  chroma-code-indexer --query "database connection" --n-results 10
  
  # Index with exclude patterns
  chroma-code-indexer --exclude "venv/*" ".git/*" "*__pycache__*"
        """
    )
    
    parser.add_argument("--path", type=str, default=".", help="Base path to index (default: current directory)")
    parser.add_argument("--query", type=str, help="Query the indexed codebase")
    parser.add_argument("--collection", type=str, default="codebase_index", help="Collection name (default: codebase_index)")
    parser.add_argument("--db-path", type=str, default=None, help="ChromaDB storage path (default: /home/{username}/mcp/chroma)")
    parser.add_argument("--patterns", type=str, nargs="+", help="File patterns to index (default: **/*.py)")
    parser.add_argument("--exclude", type=str, nargs="+", help="Patterns to exclude from indexing (default: common build/dependency directories)")
    parser.add_argument("--batch-size", type=int, default=10, help="Batch size for indexing (default: 10)")
    parser.add_argument("--no-clear", action="store_true", help="Don't clear existing documents before indexing")
    parser.add_argument("--n-results", type=int, default=5, help="Number of results to return for queries (default: 5)")
    
    args = parser.parse_args()
    
    base_path = Path(args.path).resolve()
    
    if not base_path.exists():
        logger.error(f"Path does not exist: {base_path}")
        sys.exit(1)
    
    if not base_path.is_dir():
        logger.error(f"Path is not a directory: {base_path}")
        sys.exit(1)
    
    logger.info(f"Working with directory: {base_path}")
    
    if args.query:
        success = query_codebase(
            collection_name=args.collection,
            db_path=args.db_path,
            query_text=args.query,
            n_results=args.n_results
        )
    else:
        success = index_codebase(
            base_path=base_path,
            collection_name=args.collection,
            db_path=args.db_path,
            file_patterns=args.patterns,
            exclude_patterns=args.exclude,
            batch_size=args.batch_size,
            clear_existing=not args.no_clear
        )
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
