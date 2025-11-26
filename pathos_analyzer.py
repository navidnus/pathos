"""
Pathos Rhetoric Analyzer
Measures emotional appeal and pathos rhetoric in text documents
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

import docx
import pandas as pd
import numpy as np
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from transformers import pipeline
import nltk

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger', quiet=True)


class PathosAnalyzer:
    """Analyzes text for emotional appeal and pathos rhetoric"""

    # Emotional word categories based on rhetoric research
    EMOTIONAL_WORDS = {
        'fear': ['afraid', 'terrified', 'scared', 'fear', 'terror', 'dread', 'panic',
                 'horror', 'fright', 'alarm', 'threat', 'danger', 'risk', 'peril'],
        'anger': ['angry', 'furious', 'rage', 'outrage', 'mad', 'infuriated', 'livid',
                  'irate', 'enraged', 'hostile', 'resentment', 'hatred', 'bitter'],
        'joy': ['happy', 'joyful', 'delighted', 'pleased', 'cheerful', 'elated',
                'thrilled', 'ecstatic', 'wonderful', 'amazing', 'fantastic', 'excellent'],
        'sadness': ['sad', 'depressed', 'miserable', 'sorrow', 'grief', 'despair',
                    'heartbroken', 'tragic', 'devastating', 'unfortunate', 'regret'],
        'hope': ['hope', 'optimistic', 'promising', 'bright', 'encouraging', 'inspire',
                 'aspire', 'dream', 'possibility', 'opportunity', 'future', 'potential'],
        'disgust': ['disgusting', 'revolting', 'repulsive', 'vile', 'abhorrent',
                    'offensive', 'appalling', 'sickening', 'nauseating']
    }

    # Rhetorical intensifiers that amplify pathos
    INTENSIFIERS = [
        'very', 'extremely', 'absolutely', 'completely', 'totally', 'utterly',
        'deeply', 'profoundly', 'incredibly', 'amazingly', 'astonishingly',
        'extraordinarily', 'remarkably', 'especially', 'particularly'
    ]

    def __init__(self, use_transformer=True):
        """
        Initialize the analyzer

        Args:
            use_transformer: Whether to use transformer model for emotion detection
                           (more accurate but slower)
        """
        self.vader = SentimentIntensityAnalyzer()
        self.use_transformer = use_transformer
        self.emotion_classifier = None

        if use_transformer:
            try:
                print("Loading emotion classifier (this may take a moment)...")
                self.emotion_classifier = pipeline(
                    "text-classification",
                    model="j-hartmann/emotion-english-distilroberta-base",
                    top_k=None
                )
                print("Emotion classifier loaded successfully!")
            except Exception as e:
                print(f"Warning: Could not load transformer model: {e}")
                print("Continuing with VADER and lexicon-based analysis only.")
                self.use_transformer = False

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from a Word document"""
        doc = docx.Document(file_path)
        full_text = []
        for paragraph in doc.paragraphs:
            full_text.append(paragraph.text)
        return '\n'.join(full_text)

    def analyze_vader_sentiment(self, text: str) -> Dict[str, float]:
        """Analyze sentiment using VADER"""
        scores = self.vader.polarity_scores(text)
        return {
            'vader_positive': scores['pos'],
            'vader_negative': scores['neg'],
            'vader_neutral': scores['neu'],
            'vader_compound': scores['compound']
        }

    def analyze_emotion_transformer(self, text: str) -> Dict[str, float]:
        """Analyze emotions using transformer model"""
        if not self.use_transformer or not self.emotion_classifier:
            return {}

        # Split text into chunks if too long (max 512 tokens)
        max_length = 500
        words = text.split()
        chunks = [' '.join(words[i:i+max_length]) for i in range(0, len(words), max_length)]

        all_emotions = {}
        for chunk in chunks[:5]:  # Limit to first 5 chunks for performance
            if not chunk.strip():
                continue
            try:
                results = self.emotion_classifier(chunk[:512])[0]
                for result in results:
                    emotion = result['label']
                    score = result['score']
                    if emotion in all_emotions:
                        all_emotions[emotion] = max(all_emotions[emotion], score)
                    else:
                        all_emotions[emotion] = score
            except Exception as e:
                print(f"Warning: Error processing chunk: {e}")
                continue

        return {f'emotion_{k}': v for k, v in all_emotions.items()}

    def count_emotional_words(self, text: str) -> Dict[str, int]:
        """Count emotional words by category"""
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)

        counts = {}
        for emotion, word_list in self.EMOTIONAL_WORDS.items():
            count = sum(1 for word in words if word in word_list)
            counts[f'lexicon_{emotion}'] = count

        return counts

    def count_intensifiers(self, text: str) -> int:
        """Count rhetorical intensifiers"""
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        return sum(1 for word in words if word in self.INTENSIFIERS)

    def count_exclamations(self, text: str) -> int:
        """Count exclamation marks (indicator of emotional intensity)"""
        return text.count('!')

    def count_questions(self, text: str) -> int:
        """Count question marks (rhetorical questions can be pathos appeal)"""
        return text.count('?')

    def detect_personal_pronouns(self, text: str) -> int:
        """Count personal pronouns (often used in emotional appeals)"""
        personal_pronouns = ['i', 'me', 'my', 'mine', 'we', 'us', 'our', 'you', 'your']
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        return sum(1 for word in words if word in personal_pronouns)

    def calculate_pathos_score(self, analysis_results: Dict) -> float:
        """
        Calculate overall pathos score (0-100)

        Higher scores indicate stronger emotional appeal
        """
        score = 0

        # Sentiment intensity (0-30 points)
        vader_compound = abs(analysis_results.get('vader_compound', 0))
        score += vader_compound * 30

        # Emotional word density (0-25 points)
        total_words = analysis_results.get('word_count', 1)
        emotional_words = sum(
            analysis_results.get(f'lexicon_{emotion}', 0)
            for emotion in self.EMOTIONAL_WORDS.keys()
        )
        emotional_density = min(emotional_words / total_words * 100, 25)
        score += emotional_density

        # Rhetorical devices (0-20 points)
        intensifier_density = min(analysis_results.get('intensifiers', 0) / total_words * 200, 10)
        exclamation_density = min(analysis_results.get('exclamations', 0) / total_words * 500, 10)
        score += intensifier_density + exclamation_density

        # Transformer emotion scores (0-25 points)
        if self.use_transformer:
            emotion_scores = [
                analysis_results.get(k, 0)
                for k in analysis_results.keys()
                if k.startswith('emotion_')
            ]
            if emotion_scores:
                avg_emotion = np.mean(emotion_scores)
                score += avg_emotion * 25
        else:
            # Use lexicon as fallback
            score += emotional_density

        return min(score, 100)

    def analyze_document(self, file_path: str) -> Dict:
        """
        Perform comprehensive pathos analysis on a document

        Args:
            file_path: Path to .docx file

        Returns:
            Dictionary containing all analysis results
        """
        print(f"\nAnalyzing: {os.path.basename(file_path)}")

        # Extract text
        text = self.extract_text_from_docx(file_path)

        if not text.strip():
            print("Warning: Document appears to be empty")
            return {'error': 'Empty document'}

        # Basic text statistics
        words = re.findall(r'\b\w+\b', text)
        sentences = re.split(r'[.!?]+', text)

        results = {
            'filename': os.path.basename(file_path),
            'word_count': len(words),
            'sentence_count': len([s for s in sentences if s.strip()]),
            'character_count': len(text)
        }

        # VADER sentiment analysis
        vader_results = self.analyze_vader_sentiment(text)
        results.update(vader_results)

        # Transformer emotion analysis
        if self.use_transformer:
            emotion_results = self.analyze_emotion_transformer(text)
            results.update(emotion_results)

        # Lexicon-based emotional word counting
        emotional_counts = self.count_emotional_words(text)
        results.update(emotional_counts)

        # Rhetorical features
        results['intensifiers'] = self.count_intensifiers(text)
        results['exclamations'] = self.count_exclamations(text)
        results['questions'] = self.count_questions(text)
        results['personal_pronouns'] = self.detect_personal_pronouns(text)

        # Calculate overall pathos score
        results['pathos_score'] = self.calculate_pathos_score(results)

        return results

    def analyze_directory(self, directory_path: str, output_csv: str = None) -> pd.DataFrame:
        """
        Analyze all .docx files in a directory

        Args:
            directory_path: Path to directory containing .docx files
            output_csv: Optional path to save results as CSV

        Returns:
            DataFrame with analysis results for all documents
        """
        directory = Path(directory_path)
        docx_files = list(directory.glob('*.docx'))

        if not docx_files:
            print(f"No .docx files found in {directory_path}")
            return pd.DataFrame()

        print(f"Found {len(docx_files)} Word document(s)")

        results = []
        for file_path in docx_files:
            try:
                analysis = self.analyze_document(str(file_path))
                results.append(analysis)
            except Exception as e:
                print(f"Error analyzing {file_path.name}: {e}")
                continue

        df = pd.DataFrame(results)

        if output_csv and not df.empty:
            df.to_csv(output_csv, index=False)
            print(f"\nResults saved to: {output_csv}")

        return df

    def print_summary(self, results: Dict):
        """Print a formatted summary of analysis results"""
        print("\n" + "="*60)
        print(f"PATHOS RHETORIC ANALYSIS: {results.get('filename', 'Unknown')}")
        print("="*60)

        print(f"\n📊 Document Statistics:")
        print(f"  Words: {results.get('word_count', 0)}")
        print(f"  Sentences: {results.get('sentence_count', 0)}")

        print(f"\n🎯 Overall Pathos Score: {results.get('pathos_score', 0):.1f}/100")

        if results.get('pathos_score', 0) >= 70:
            print("  ➜ VERY HIGH emotional appeal")
        elif results.get('pathos_score', 0) >= 50:
            print("  ➜ HIGH emotional appeal")
        elif results.get('pathos_score', 0) >= 30:
            print("  ➜ MODERATE emotional appeal")
        else:
            print("  ➜ LOW emotional appeal")

        print(f"\n💭 Sentiment Analysis (VADER):")
        print(f"  Positive: {results.get('vader_positive', 0):.3f}")
        print(f"  Negative: {results.get('vader_negative', 0):.3f}")
        print(f"  Compound: {results.get('vader_compound', 0):.3f}")

        if self.use_transformer:
            print(f"\n😊 Emotion Detection (AI Model):")
            emotion_keys = [k for k in results.keys() if k.startswith('emotion_')]
            if emotion_keys:
                sorted_emotions = sorted(
                    [(k.replace('emotion_', ''), results[k]) for k in emotion_keys],
                    key=lambda x: x[1],
                    reverse=True
                )
                for emotion, score in sorted_emotions[:5]:
                    print(f"  {emotion.capitalize()}: {score:.3f}")

        print(f"\n📖 Emotional Word Counts:")
        for emotion in self.EMOTIONAL_WORDS.keys():
            count = results.get(f'lexicon_{emotion}', 0)
            if count > 0:
                print(f"  {emotion.capitalize()}: {count}")

        print(f"\n🎭 Rhetorical Features:")
        print(f"  Intensifiers: {results.get('intensifiers', 0)}")
        print(f"  Exclamation marks: {results.get('exclamations', 0)}")
        print(f"  Questions: {results.get('questions', 0)}")
        print(f"  Personal pronouns: {results.get('personal_pronouns', 0)}")

        print("\n" + "="*60 + "\n")


def main():
    """Example usage"""
    import argparse

    parser = argparse.ArgumentParser(description='Analyze pathos rhetoric in Word documents')
    parser.add_argument('path', help='Path to .docx file or directory')
    parser.add_argument('--no-transformer', action='store_true',
                       help='Disable transformer model (faster but less accurate)')
    parser.add_argument('--output', '-o', help='Output CSV file path')

    args = parser.parse_args()

    # Initialize analyzer
    analyzer = PathosAnalyzer(use_transformer=not args.no_transformer)

    # Check if path is file or directory
    path = Path(args.path)

    if path.is_file() and path.suffix == '.docx':
        # Single file analysis
        results = analyzer.analyze_document(str(path))
        analyzer.print_summary(results)

        if args.output:
            df = pd.DataFrame([results])
            df.to_csv(args.output, index=False)
            print(f"Results saved to: {args.output}")

    elif path.is_dir():
        # Directory analysis
        output_csv = args.output or 'pathos_analysis_results.csv'
        df = analyzer.analyze_directory(str(path), output_csv)

        if not df.empty:
            print("\n" + "="*60)
            print("SUMMARY OF ALL DOCUMENTS")
            print("="*60)
            print(f"\nAverage Pathos Score: {df['pathos_score'].mean():.1f}/100")
            print(f"Highest Score: {df['pathos_score'].max():.1f} ({df.loc[df['pathos_score'].idxmax(), 'filename']})")
            print(f"Lowest Score: {df['pathos_score'].min():.1f} ({df.loc[df['pathos_score'].idxmin(), 'filename']})")

    else:
        print(f"Error: {path} is not a valid .docx file or directory")


if __name__ == '__main__':
    main()
