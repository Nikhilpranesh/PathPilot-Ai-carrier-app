"""
Text cleaning and preprocessing for the Career Path Advisor.

This module handles text normalization, tokenization, and cleaning
for both user inputs and career descriptions.
"""

import re
import string
from typing import List, Set
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer, PorterStemmer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')


class TextCleaner:
    """Text cleaning and preprocessing utility class."""

    def __init__(self):
        """Initialize the text cleaner with NLTK components."""
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.stemmer = PorterStemmer()

        # Custom stop words for career-related content
        self.custom_stops = {
            'job', 'career', 'position', 'role', 'work', 'working',
            'experience', 'skill', 'skills', 'ability', 'abilities',
            'knowledge', 'understanding', 'familiarity', 'proficiency'
        }

        # Add custom stops to NLTK stops
        self.stop_words.update(self.custom_stops)

    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text input.

        Args:
            text: Raw text input

        Returns:
            Cleaned and normalized text
        """
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)

        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)

        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove leading/trailing whitespace
        text = text.strip()

        return text

    def tokenize_text(self, text: str) -> List[str]:
        """
        Tokenize text into words.

        Args:
            text: Cleaned text

        Returns:
            List of tokens
        """
        if not text:
            return []

        # Tokenize
        tokens = word_tokenize(text)

        # Remove punctuation and numbers
        tokens = [token for token in tokens if token.isalpha()]

        return tokens

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """
        Remove stop words from tokens.

        Args:
            tokens: List of word tokens

        Returns:
            Tokens with stop words removed
        """
        return [token for token in tokens if token.lower() not in self.stop_words]

    def lemmatize_tokens(self, tokens: List[str]) -> List[str]:
        """
        Lemmatize tokens to their base form.

        Args:
            tokens: List of word tokens

        Returns:
            Lemmatized tokens
        """
        return [self.lemmatizer.lemmatize(token) for token in tokens]

    def stem_tokens(self, tokens: List[str]) -> List[str]:
        """
        Stem tokens to their root form.

        Args:
            tokens: List of word tokens

        Returns:
            Stemmed tokens
        """
        return [self.stemmer.stem(token) for token in tokens]

    def process_text(self, text: str, use_lemmatization: bool = True, use_stemming: bool = False) -> List[str]:
        """
        Complete text processing pipeline.

        Args:
            text: Raw text input
            use_lemmatization: Whether to use lemmatization
            use_stemming: Whether to use stemming

        Returns:
            Processed tokens
        """
        # Clean text
        clean_text = self.clean_text(text)

        # Tokenize
        tokens = self.tokenize_text(clean_text)

        # Remove stop words
        tokens = self.remove_stopwords(tokens)

        # Apply lemmatization or stemming
        if use_lemmatization:
            tokens = self.lemmatize_tokens(tokens)
        elif use_stemming:
            tokens = self.stem_tokens(tokens)

        # Remove duplicates while preserving order
        seen = set()
        unique_tokens = []
        for token in tokens:
            if token not in seen:
                seen.add(token)
                unique_tokens.append(token)

        return unique_tokens

    def extract_key_phrases(self, text: str, min_length: int = 2, max_length: int = 4) -> List[str]:
        """
        Extract key phrases from text.

        Args:
            text: Input text
            min_length: Minimum phrase length
            max_length: Maximum phrase length

        Returns:
            List of key phrases
        """
        tokens = self.process_text(text, use_lemmatization=True, use_stemming=False)

        phrases = []
        for length in range(min_length, max_length + 1):
            for i in range(len(tokens) - length + 1):
                phrase = ' '.join(tokens[i:i + length])
                phrases.append(phrase)

        return phrases


# Global instance
text_cleaner = TextCleaner()


def clean_text(text: str) -> str:
    """Convenience function for text cleaning."""
    return text_cleaner.clean_text(text)


def process_text(text: str, **kwargs) -> List[str]:
    """Convenience function for complete text processing."""
    return text_cleaner.process_text(text, **kwargs)
