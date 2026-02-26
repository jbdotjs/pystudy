#!/usr/bin/env python3
"""
Project: Text Analyzer
======================

A comprehensive text analysis tool that demonstrates:
- Regular expressions and pattern matching
- Natural language processing basics
- Text statistics and metrics
- Sentiment analysis (basic)
- Document similarity comparison
- Text preprocessing and cleaning
- Export and visualization
- Command-line interface
"""

import re
import string
import math
from collections import Counter, defaultdict
from typing import Dict, List, Tuple, Set, Optional, Any
from dataclasses import dataclass, field
from pathlib import Path
import json
import csv
import argparse
import sys
from datetime import datetime

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class TextStats:
    """Container for text statistics."""
    char_count: int = 0
    word_count: int = 0
    sentence_count: int = 0
    paragraph_count: int = 0
    line_count: int = 0
    avg_word_length: float = 0.0
    avg_sentence_length: float = 0.0
    readability_score: float = 0.0
    unique_words: int = 0
    word_frequency: Dict[str, int] = field(default_factory=dict)

@dataclass
class SentimentResult:
    """Container for sentiment analysis results."""
    polarity: float = 0.0  # -1 (negative) to 1 (positive)
    subjectivity: float = 0.0  # 0 (objective) to 1 (subjective)
    positive_words: List[str] = field(default_factory=list)
    negative_words: List[str] = field(default_factory=list)
    neutral_words: List[str] = field(default_factory=list)

@dataclass
class DocumentSimilarity:
    """Container for document similarity results."""
    cosine_similarity: float = 0.0
    jaccard_similarity: float = 0.0
    common_words: List[str] = field(default_factory=list)
    unique_words_doc1: List[str] = field(default_factory=list)
    unique_words_doc2: List[str] = field(default_factory=list)

class TextAnalyzer:
    """Main text analysis class."""

    def __init__(self):
        """Initialize text analyzer."""
        self.stop_words = self._load_stop_words()
        self.positive_words = self._load_sentiment_words('positive')
        self.negative_words = self._load_sentiment_words('negative')

    def _load_stop_words(self) -> Set[str]:
        """Load common English stop words."""
        return {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'were', 'will', 'with', 'the', 'this', 'but', 'they',
            'have', 'had', 'what', 'said', 'each', 'which', 'she', 'do',
            'how', 'their', 'if', 'up', 'out', 'many', 'then', 'them', 'these',
            'so', 'some', 'her', 'would', 'make', 'like', 'into', 'him', 'time',
            'two', 'more', 'very', 'when', 'come', 'may', 'see', 'use', 'no',
            'way', 'could', 'my', 'than', 'first', 'been', 'call', 'who', 'oil',
            'sit', 'now', 'find', 'down', 'day', 'did', 'get', 'has', 'him',
            'his', 'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way',
            'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use'
        }

    def _load_sentiment_words(self, sentiment_type: str) -> Set[str]:
        """Load sentiment word lists."""
        if sentiment_type == 'positive':
            return {
                'amazing', 'awesome', 'excellent', 'fantastic', 'good', 'great',
                'happy', 'love', 'wonderful', 'perfect', 'beautiful', 'brilliant',
                'outstanding', 'superb', 'magnificent', 'marvelous', 'terrific',
                'fabulous', 'incredible', 'phenomenal', 'remarkable', 'splendid',
                'positive', 'best', 'better', 'superior', 'delightful', 'pleasant',
                'enjoyable', 'satisfying', 'successful', 'beneficial', 'valuable',
                'helpful', 'useful', 'effective', 'efficient', 'impressive',
                'inspiring', 'motivating', 'encouraging', 'uplifting', 'joyful'
            }
        else:  # negative
            return {
                'awful', 'bad', 'terrible', 'horrible', 'hate', 'disgusting',
                'disappointing', 'poor', 'worst', 'pathetic', 'useless', 'boring',
                'annoying', 'frustrating', 'irritating', 'unpleasant', 'nasty',
                'ugly', 'stupid', 'ridiculous', 'absurd', 'nonsense', 'wrong',
                'false', 'fake', 'dishonest', 'corrupt', 'evil', 'wicked',
                'harmful', 'dangerous', 'threatening', 'scary', 'fearful',
                'worried', 'anxious', 'stressed', 'depressed', 'sad', 'unhappy',
                'miserable', 'tragic', 'disaster', 'failure', 'problem',
                'difficult', 'hard', 'impossible', 'hopeless', 'meaningless'
            }

    # ============================================================================
    # TEXT PREPROCESSING
    # ============================================================================

    def clean_text(self, text: str, remove_punctuation: bool = False,
                   remove_numbers: bool = False, lowercase: bool = True) -> str:
        """Clean and preprocess text."""
        # Handle None or empty text
        if not text:
            return ""

        cleaned = text

        # Convert to lowercase
        if lowercase:
            cleaned = cleaned.lower()

        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned)

        # Remove punctuation if requested
        if remove_punctuation:
            cleaned = cleaned.translate(str.maketrans('', '', string.punctuation))

        # Remove numbers if requested
        if remove_numbers:
            cleaned = re.sub(r'\d+', '', cleaned)

        return cleaned.strip()

    def tokenize_words(self, text: str, remove_stop_words: bool = False,
                      min_length: int = 1) -> List[str]:
        """Tokenize text into words."""
        # Clean text and split into words
        cleaned = self.clean_text(text, remove_punctuation=True, lowercase=True)
        words = re.findall(r'\b\w+\b', cleaned)

        # Filter by length
        words = [word for word in words if len(word) >= min_length]

        # Remove stop words if requested
        if remove_stop_words:
            words = [word for word in words if word not in self.stop_words]

        return words

    def tokenize_sentences(self, text: str) -> List[str]:
        """Tokenize text into sentences."""
        # Simple sentence splitting on common terminators
        sentences = re.split(r'[.!?]+', text)
        return [sentence.strip() for sentence in sentences if sentence.strip()]

    def extract_patterns(self, text: str, patterns: Dict[str, str]) -> Dict[str, List[str]]:
        """Extract patterns from text using regex."""
        results = {}

        for pattern_name, pattern in patterns.items():
            try:
                matches = re.findall(pattern, text, re.IGNORECASE)
                results[pattern_name] = matches if isinstance(matches[0], str) else [m[0] for m in matches] if matches else []
            except (IndexError, re.error):
                results[pattern_name] = []

        return results

    # ============================================================================
    # BASIC TEXT STATISTICS
    # ============================================================================

    def calculate_basic_stats(self, text: str) -> TextStats:
        """Calculate basic text statistics."""
        if not text:
            return TextStats()

        stats = TextStats()

        # Character count
        stats.char_count = len(text)

        # Line count
        stats.line_count = len(text.splitlines())

        # Paragraph count (empty lines separate paragraphs)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        stats.paragraph_count = len(paragraphs)

        # Word tokenization
        words = self.tokenize_words(text)
        stats.word_count = len(words)
        stats.unique_words = len(set(words))

        # Word frequency
        stats.word_frequency = dict(Counter(words).most_common(50))

        # Average word length
        if words:
            stats.avg_word_length = sum(len(word) for word in words) / len(words)

        # Sentence tokenization
        sentences = self.tokenize_sentences(text)
        stats.sentence_count = len(sentences)

        # Average sentence length
        if sentences:
            sentence_word_counts = [len(self.tokenize_words(sentence)) for sentence in sentences]
            stats.avg_sentence_length = sum(sentence_word_counts) / len(sentence_word_counts)

        # Calculate readability score (simplified Flesch Reading Ease)
        stats.readability_score = self._calculate_readability(text, stats)

        return stats

    def _calculate_readability(self, text: str, stats: TextStats) -> float:
        """Calculate readability score (Flesch Reading Ease)."""
        if stats.sentence_count == 0 or stats.word_count == 0:
            return 0.0

        # Count syllables (simplified: vowel groups)
        syllable_count = 0
        for word in self.tokenize_words(text):
            syllables = len(re.findall(r'[aeiouAEIOU]+', word))
            syllable_count += max(1, syllables)  # At least 1 syllable per word

        # Flesch Reading Ease formula
        avg_sentence_length = stats.word_count / stats.sentence_count
        avg_syllables_per_word = syllable_count / stats.word_count

        score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        return max(0, min(100, score))  # Clamp between 0-100

    # ============================================================================
    # SENTIMENT ANALYSIS
    # ============================================================================

    def analyze_sentiment(self, text: str) -> SentimentResult:
        """Perform basic sentiment analysis."""
        words = self.tokenize_words(text, remove_stop_words=True)
        result = SentimentResult()

        if not words:
            return result

        # Categorize words
        for word in words:
            if word in self.positive_words:
                result.positive_words.append(word)
            elif word in self.negative_words:
                result.negative_words.append(word)
            else:
                result.neutral_words.append(word)

        # Calculate polarity (-1 to 1)
        positive_count = len(result.positive_words)
        negative_count = len(result.negative_words)
        total_sentiment_words = positive_count + negative_count

        if total_sentiment_words > 0:
            result.polarity = (positive_count - negative_count) / total_sentiment_words
        else:
            result.polarity = 0.0

        # Calculate subjectivity (0 to 1)
        total_words = len(words)
        if total_words > 0:
            result.subjectivity = total_sentiment_words / total_words
        else:
            result.subjectivity = 0.0

        return result

    # ============================================================================
    # ADVANCED TEXT ANALYSIS
    # ============================================================================

    def extract_keywords(self, text: str, top_n: int = 20, min_frequency: int = 2) -> List[Tuple[str, int]]:
        """Extract keywords using TF-IDF-like scoring."""
        words = self.tokenize_words(text, remove_stop_words=True, min_length=3)

        if not words:
            return []

        # Calculate word frequencies
        word_freq = Counter(words)

        # Filter by minimum frequency
        word_freq = {word: freq for word, freq in word_freq.items() if freq >= min_frequency}

        # Simple TF-IDF approximation (without document corpus)
        # For single document, we'll use frequency and word length as factors
        scored_words = []
        total_words = len(words)

        for word, freq in word_freq.items():
            # Term frequency
            tf = freq / total_words

            # Simple scoring: frequency * length bonus
            length_bonus = min(len(word) / 10, 1.0)  # Longer words get slight bonus
            score = tf * (1 + length_bonus)

            scored_words.append((word, freq, score))

        # Sort by score and return top N
        scored_words.sort(key=lambda x: x[2], reverse=True)
        return [(word, freq) for word, freq, score in scored_words[:top_n]]

    def analyze_ngrams(self, text: str, n: int = 2, top_k: int = 10) -> List[Tuple[str, int]]:
        """Analyze n-grams (word combinations)."""
        words = self.tokenize_words(text, remove_stop_words=True)

        if len(words) < n:
            return []

        # Generate n-grams
        ngrams = []
        for i in range(len(words) - n + 1):
            ngram = ' '.join(words[i:i + n])
            ngrams.append(ngram)

        # Count frequencies
        ngram_freq = Counter(ngrams)
        return ngram_freq.most_common(top_k)

    def detect_language_patterns(self, text: str) -> Dict[str, Any]:
        """Detect various language patterns and features."""
        patterns = {
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'urls': r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            'phone_numbers': r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            'dates': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'times': r'\b\d{1,2}:\d{2}(?::\d{2})?\s?(?:AM|PM|am|pm)?\b',
            'hashtags': r'#\w+',
            'mentions': r'@\w+',
            'currencies': r'\$\d+(?:\.\d{2})?',
            'percentages': r'\d+(?:\.\d+)?%',
            'capitalized_words': r'\b[A-Z][A-Z]+\b'
        }

        extracted = self.extract_patterns(text, patterns)

        # Add some analysis
        result = extracted.copy()
        result['statistics'] = {
            'total_emails': len(extracted['emails']),
            'total_urls': len(extracted['urls']),
            'total_phone_numbers': len(extracted['phone_numbers']),
            'total_dates': len(extracted['dates']),
            'has_social_media_content': len(extracted['hashtags']) > 0 or len(extracted['mentions']) > 0,
            'contains_financial_info': len(extracted['currencies']) > 0 or len(extracted['percentages']) > 0
        }

        return result

    # ============================================================================
    # DOCUMENT SIMILARITY
    # ============================================================================

    def calculate_similarity(self, text1: str, text2: str) -> DocumentSimilarity:
        """Calculate similarity between two documents."""
        # Tokenize both texts
        words1 = set(self.tokenize_words(text1, remove_stop_words=True))
        words2 = set(self.tokenize_words(text2, remove_stop_words=True))

        result = DocumentSimilarity()

        # Jaccard similarity
        intersection = words1.intersection(words2)
        union = words1.union(words2)

        if union:
            result.jaccard_similarity = len(intersection) / len(union)

        # Cosine similarity (using word frequency vectors)
        result.cosine_similarity = self._calculate_cosine_similarity(text1, text2)

        # Word analysis
        result.common_words = list(intersection)
        result.unique_words_doc1 = list(words1 - words2)
        result.unique_words_doc2 = list(words2 - words1)

        return result

    def _calculate_cosine_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity using TF vectors."""
        words1 = self.tokenize_words(text1, remove_stop_words=True)
        words2 = self.tokenize_words(text2, remove_stop_words=True)

        # Create frequency vectors
        freq1 = Counter(words1)
        freq2 = Counter(words2)

        # Get all unique words
        all_words = set(freq1.keys()).union(set(freq2.keys()))

        if not all_words:
            return 0.0

        # Create vectors
        vector1 = [freq1.get(word, 0) for word in all_words]
        vector2 = [freq2.get(word, 0) for word in all_words]

        # Calculate cosine similarity
        dot_product = sum(a * b for a, b in zip(vector1, vector2))
        magnitude1 = math.sqrt(sum(a * a for a in vector1))
        magnitude2 = math.sqrt(sum(a * a for a in vector2))

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)

    # ============================================================================
    # TEXT SUMMARIZATION (BASIC)
    # ============================================================================

    def extractive_summary(self, text: str, num_sentences: int = 3) -> str:
        """Create extractive summary by selecting top sentences."""
        sentences = self.tokenize_sentences(text)

        if len(sentences) <= num_sentences:
            return text

        # Score sentences based on word frequency
        words = self.tokenize_words(text, remove_stop_words=True)
        word_freq = Counter(words)

        # Score each sentence
        sentence_scores = []
        for i, sentence in enumerate(sentences):
            sentence_words = self.tokenize_words(sentence, remove_stop_words=True)
            score = sum(word_freq.get(word, 0) for word in sentence_words)

            # Normalize by sentence length
            if sentence_words:
                score = score / len(sentence_words)

            sentence_scores.append((score, i, sentence))

        # Sort by score and take top sentences
        sentence_scores.sort(reverse=True)
        top_sentences = sentence_scores[:num_sentences]

        # Sort by original order
        top_sentences.sort(key=lambda x: x[1])

        return ' '.join([sentence for _, _, sentence in top_sentences])

    # ============================================================================
    # EXPORT AND REPORTING
    # ============================================================================

    def generate_report(self, text: str, include_detailed: bool = True) -> Dict[str, Any]:
        """Generate comprehensive text analysis report."""
        report = {
            'metadata': {
                'analysis_date': datetime.now().isoformat(),
                'text_preview': text[:200] + "..." if len(text) > 200 else text,
                'text_length': len(text)
            }
        }

        # Basic statistics
        stats = self.calculate_basic_stats(text)
        report['basic_stats'] = {
            'characters': stats.char_count,
            'words': stats.word_count,
            'sentences': stats.sentence_count,
            'paragraphs': stats.paragraph_count,
            'unique_words': stats.unique_words,
            'avg_word_length': round(stats.avg_word_length, 2),
            'avg_sentence_length': round(stats.avg_sentence_length, 2),
            'readability_score': round(stats.readability_score, 2),
            'readability_level': self._interpret_readability(stats.readability_score)
        }

        # Sentiment analysis
        sentiment = self.analyze_sentiment(text)
        report['sentiment'] = {
            'polarity': round(sentiment.polarity, 3),
            'polarity_label': self._interpret_polarity(sentiment.polarity),
            'subjectivity': round(sentiment.subjectivity, 3),
            'positive_words_count': len(sentiment.positive_words),
            'negative_words_count': len(sentiment.negative_words),
            'neutral_words_count': len(sentiment.neutral_words)
        }

        # Keywords
        keywords = self.extract_keywords(text)
        report['keywords'] = keywords[:10]

        # Language patterns
        patterns = self.detect_language_patterns(text)
        report['patterns'] = patterns['statistics']

        # N-grams
        bigrams = self.analyze_ngrams(text, n=2, top_k=5)
        trigrams = self.analyze_ngrams(text, n=3, top_k=5)
        report['ngrams'] = {
            'bigrams': bigrams,
            'trigrams': trigrams
        }

        if include_detailed:
            # Word frequency (top 20)
            report['word_frequency'] = dict(Counter(self.tokenize_words(text, remove_stop_words=True)).most_common(20))

            # Detailed sentiment words
            report['sentiment_details'] = {
                'positive_words': sentiment.positive_words[:10],
                'negative_words': sentiment.negative_words[:10]
            }

            # Summary
            if len(text) > 500:  # Only for longer texts
                report['summary'] = self.extractive_summary(text, num_sentences=3)

        return report

    def _interpret_readability(self, score: float) -> str:
        """Interpret readability score."""
        if score >= 90:
            return "Very Easy"
        elif score >= 80:
            return "Easy"
        elif score >= 70:
            return "Fairly Easy"
        elif score >= 60:
            return "Standard"
        elif score >= 50:
            return "Fairly Difficult"
        elif score >= 30:
            return "Difficult"
        else:
            return "Very Difficult"

    def _interpret_polarity(self, polarity: float) -> str:
        """Interpret sentiment polarity."""
        if polarity > 0.1:
            return "Positive"
        elif polarity < -0.1:
            return "Negative"
        else:
            return "Neutral"

    def export_to_json(self, report: Dict[str, Any], filename: str):
        """Export analysis report to JSON."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"✓ Report exported to {filename}")

    def export_to_csv(self, report: Dict[str, Any], filename: str):
        """Export key metrics to CSV."""
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Metric', 'Value'])

            # Basic stats
            for key, value in report['basic_stats'].items():
                writer.writerow([key, value])

            # Sentiment
            writer.writerow(['sentiment_polarity', report['sentiment']['polarity']])
            writer.writerow(['sentiment_label', report['sentiment']['polarity_label']])
            writer.writerow(['sentiment_subjectivity', report['sentiment']['subjectivity']])

            # Top keywords
            for i, (keyword, freq) in enumerate(report['keywords'][:5]):
                writer.writerow([f'keyword_{i+1}', f'{keyword} ({freq})'])

        print(f"✓ Metrics exported to {filename}")

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main function with command line interface."""
    parser = argparse.ArgumentParser(description="Text Analyzer Tool")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze text file')
    analyze_parser.add_argument('file', help='Text file to analyze')
    analyze_parser.add_argument('--output', help='Output file for report (JSON or CSV)')
    analyze_parser.add_argument('--detailed', action='store_true', help='Include detailed analysis')

    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare two text files')
    compare_parser.add_argument('file1', help='First text file')
    compare_parser.add_argument('file2', help='Second text file')

    # Keywords command
    keywords_parser = subparsers.add_parser('keywords', help='Extract keywords from text')
    keywords_parser.add_argument('file', help='Text file')
    keywords_parser.add_argument('--top', type=int, default=20, help='Number of top keywords')

    # Sentiment command
    sentiment_parser = subparsers.add_parser('sentiment', help='Analyze sentiment')
    sentiment_parser.add_argument('file', help='Text file')

    # Summary command
    summary_parser = subparsers.add_parser('summary', help='Generate text summary')
    summary_parser.add_argument('file', help='Text file')
    summary_parser.add_argument('--sentences', type=int, default=3, help='Number of sentences in summary')

    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run demonstration')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    analyzer = TextAnalyzer()

    try:
        if args.command == 'demo':
            print("📝 Text Analyzer Demo")
            print("=" * 50)

            # Demo text
            demo_text = """
            Natural language processing (NLP) is a fascinating field that combines computer science,
            artificial intelligence, and linguistics. It enables computers to understand, interpret,
            and generate human language in a valuable way.

            Applications of NLP include machine translation, sentiment analysis, chatbots, and text
            summarization. These technologies are transforming how we interact with computers and
            process information. The future of NLP looks incredibly promising with advances in
            deep learning and transformer models.

            However, challenges remain in understanding context, sarcasm, and cultural nuances.
            Despite these difficulties, NLP continues to evolve rapidly, making significant
            improvements in accuracy and capability.
            """

            print("📄 Demo Text:")
            print(demo_text.strip())

            # Generate comprehensive report
            print(f"\n📊 Analysis Results:")
            print("-" * 30)

            report = analyzer.generate_report(demo_text, include_detailed=True)

            # Display key results
            stats = report['basic_stats']
            print(f"Words: {stats['words']}")
            print(f"Sentences: {stats['sentences']}")
            print(f"Readability: {stats['readability_level']} ({stats['readability_score']:.1f})")

            sentiment = report['sentiment']
            print(f"Sentiment: {sentiment['polarity_label']} ({sentiment['polarity']:.3f})")
            print(f"Subjectivity: {sentiment['subjectivity']:.3f}")

            print(f"\n🔑 Top Keywords:")
            for word, freq in report['keywords'][:5]:
                print(f"  {word}: {freq}")

            print(f"\n📈 Bigrams:")
            for bigram, freq in report['ngrams']['bigrams'][:3]:
                print(f"  '{bigram}': {freq}")

            if 'summary' in report:
                print(f"\n📝 Summary:")
                print(f"  {report['summary']}")

            print(f"\n🔍 Language Patterns:")
            patterns = report['patterns']
            for pattern, found in patterns.items():
                if found:
                    print(f"  {pattern}: {found}")

            return

        # Load text file for other commands
        def load_text_file(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                print(f"Error reading file {filename}: {e}")
                return None

        if args.command == 'analyze':
            text = load_text_file(args.file)
            if text is None:
                return 1

            print(f"📊 Analyzing: {args.file}")
            report = analyzer.generate_report(text, include_detailed=args.detailed)

            # Display summary
            stats = report['basic_stats']
            sentiment = report['sentiment']

            print(f"\n📈 Basic Statistics:")
            print(f"  Characters: {stats['characters']:,}")
            print(f"  Words: {stats['words']:,}")
            print(f"  Sentences: {stats['sentences']:,}")
            print(f"  Paragraphs: {stats['paragraphs']:,}")
            print(f"  Unique words: {stats['unique_words']:,}")
            print(f"  Avg word length: {stats['avg_word_length']:.1f}")
            print(f"  Avg sentence length: {stats['avg_sentence_length']:.1f}")
            print(f"  Readability: {stats['readability_level']} ({stats['readability_score']:.1f})")

            print(f"\n😊 Sentiment Analysis:")
            print(f"  Polarity: {sentiment['polarity_label']} ({sentiment['polarity']:.3f})")
            print(f"  Subjectivity: {sentiment['subjectivity']:.3f}")
            print(f"  Positive words: {sentiment['positive_words_count']}")
            print(f"  Negative words: {sentiment['negative_words_count']}")

            print(f"\n🔑 Top Keywords:")
            for word, freq in report['keywords'][:10]:
                print(f"  {word}: {freq}")

            # Export if requested
            if args.output:
                if args.output.endswith('.json'):
                    analyzer.export_to_json(report, args.output)
                else:
                    analyzer.export_to_csv(report, args.output)

        elif args.command == 'compare':
            text1 = load_text_file(args.file1)
            text2 = load_text_file(args.file2)

            if text1 is None or text2 is None:
                return 1

            print(f"🔍 Comparing: {args.file1} vs {args.file2}")
            similarity = analyzer.calculate_similarity(text1, text2)

            print(f"\n📊 Similarity Results:")
            print(f"  Cosine similarity: {similarity.cosine_similarity:.3f}")
            print(f"  Jaccard similarity: {similarity.jaccard_similarity:.3f}")
            print(f"  Common words: {len(similarity.common_words)}")
            print(f"  Unique to doc1: {len(similarity.unique_words_doc1)}")
            print(f"  Unique to doc2: {len(similarity.unique_words_doc2)}")

            if similarity.common_words:
                print(f"\n🤝 Common words (sample):")
                for word in similarity.common_words[:10]:
                    print(f"  {word}")

        elif args.command == 'keywords':
            text = load_text_file(args.file)
            if text is None:
                return 1

            print(f"🔑 Extracting keywords from: {args.file}")
            keywords = analyzer.extract_keywords(text, top_n=args.top)

            print(f"\n📈 Top {len(keywords)} Keywords:")
            for i, (word, freq) in enumerate(keywords, 1):
                print(f"  {i:2d}. {word}: {freq}")

        elif args.command == 'sentiment':
            text = load_text_file(args.file)
            if text is None:
                return 1

            print(f"😊 Analyzing sentiment: {args.file}")
            sentiment = analyzer.analyze_sentiment(text)

            print(f"\n📊 Sentiment Results:")
            print(f"  Polarity: {analyzer._interpret_polarity(sentiment.polarity)} ({sentiment.polarity:.3f})")
            print(f"  Subjectivity: {sentiment.subjectivity:.3f}")

            if sentiment.positive_words:
                print(f"\n😊 Positive words:")
                for word in sentiment.positive_words[:10]:
                    print(f"    {word}")

            if sentiment.negative_words:
                print(f"\n😞 Negative words:")
                for word in sentiment.negative_words[:10]:
                    print(f"    {word}")

        elif args.command == 'summary':
            text = load_text_file(args.file)
            if text is None:
                return 1

            print(f"📝 Generating summary: {args.file}")
            summary = analyzer.extractive_summary(text, num_sentences=args.sentences)

            print(f"\n📄 Summary ({args.sentences} sentences):")
            print(f"{summary}")

    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    main()