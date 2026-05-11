"""Utility functions for PageIndex AI"""

import os
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


def ensure_directories_exist(base_dir: str = "./storage"):
    """Ensure all required directories exist"""
    directories = [
        base_dir,
        f"{base_dir}/uploaded_files",
        f"{base_dir}/parsed_documents",
        f"{base_dir}/reasoning_trees",
        f"{base_dir}/logs",
    ]
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)


def generate_file_hash(file_path: str) -> str:
    """Generate hash of file for integrity checking"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def save_json(data: Dict[str, Any], file_path: str):
    """Save data as JSON"""
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)


def load_json(file_path: str) -> Dict[str, Any]:
    """Load JSON file"""
    with open(file_path, "r") as f:
        return json.load(f)


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove extra whitespace
    text = " ".join(text.split())
    # Remove special characters but keep punctuation
    text = text.replace("\x00", "")
    return text.strip()


def split_into_sections(text: str, min_length: int = 100) -> List[str]:
    """Split text into sections by newlines"""
    sections = []
    for section in text.split("\n\n"):
        section = section.strip()
        if len(section) >= min_length:
            sections.append(section)
    return sections


def extract_keywords(text: str, top_k: int = 5) -> List[str]:
    """Simple keyword extraction (would be enhanced in production)"""
    # Convert to lowercase and split
    words = text.lower().split()

    # Filter common words
    stopwords = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "is", "are", "was", "were", "be", "been", "being", "have", "has",
        "had", "do", "does", "did", "will", "would", "could", "should", "may",
        "might", "can", "this", "that", "these", "those", "i", "you", "he",
        "she", "it", "we", "they", "what", "which", "who", "when", "where",
        "why", "how"
    }

    keywords = [w for w in words if w not in stopwords and len(w) > 3]
    # Return top keywords by frequency
    from collections import Counter
    keyword_freq = Counter(keywords)
    return [word for word, _ in keyword_freq.most_common(top_k)]


def count_tokens_estimate(text: str) -> int:
    """Rough estimate of token count (1 token ≈ 4 characters)"""
    return len(text) // 4


def format_timestamp() -> str:
    """Get formatted timestamp"""
    return datetime.now().isoformat()
