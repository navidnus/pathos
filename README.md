# Pathos Rhetoric Analyzer

Measure emotional appeal and pathos rhetoric in Word documents using advanced NLP and sentiment analysis.

## Features

- **Multi-Method Analysis**: Combines VADER sentiment analysis, transformer-based emotion detection, and lexicon-based word counting
- **Comprehensive Metrics**: Measures emotional intensity, specific emotions (fear, joy, anger, etc.), and rhetorical devices
- **Pathos Scoring**: Generates an overall pathos score (0-100) indicating strength of emotional appeal
- **Batch Processing**: Analyze multiple documents at once and export to CSV
- **Detailed Reports**: Get insights on sentiment, emotions, and rhetorical features

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Download NLTK data** (done automatically on first run):
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('averaged_perceptron_tagger')"
   ```

## Quick Start

### Analyze a Single Document

```bash
python pathos_analyzer.py documents/your_file.docx
```

### Analyze All Documents in a Directory

```bash
python pathos_analyzer.py documents/
```

### Save Results to CSV

```bash
python pathos_analyzer.py documents/ --output results.csv
```

### Fast Mode (Without Transformer Model)

```bash
python pathos_analyzer.py documents/ --no-transformer
```

## Usage Examples

### Command Line

```bash
# Single file with detailed output
python pathos_analyzer.py my_speech.docx

# Directory analysis with CSV export
python pathos_analyzer.py ./documents --output analysis.csv

# Fast analysis (lexicon + VADER only)
python pathos_analyzer.py ./documents --no-transformer
```

### Python API

```python
from pathos_analyzer import PathosAnalyzer

# Initialize analyzer
analyzer = PathosAnalyzer(use_transformer=True)

# Analyze single document
results = analyzer.analyze_document('speech.docx')
analyzer.print_summary(results)

# Access specific metrics
print(f"Pathos Score: {results['pathos_score']:.1f}/100")
print(f"Fear words: {results['lexicon_fear']}")
print(f"Sentiment: {results['vader_compound']}")

# Analyze directory
df = analyzer.analyze_directory('documents/', output_csv='results.csv')

# Filter high-emotion documents
high_emotion = df[df['pathos_score'] > 70]
```

See `example_usage.py` for more examples.

## Understanding the Metrics

### Pathos Score (0-100)
Overall measure of emotional appeal:
- **70-100**: Very high emotional appeal
- **50-69**: High emotional appeal
- **30-49**: Moderate emotional appeal
- **0-29**: Low emotional appeal

### Sentiment Metrics (VADER)
- **Positive/Negative/Neutral**: Proportion of each sentiment (0-1)
- **Compound**: Overall sentiment intensity (-1 to +1)

### Emotion Detection (Transformer Model)
Fine-grained emotion classification:
- Joy, Sadness, Anger, Fear, Surprise, Disgust, Neutral

### Emotional Word Counts
Number of words in each category:
- Fear, Anger, Joy, Sadness, Hope, Disgust

### Rhetorical Features
- **Intensifiers**: Words that amplify emotion (very, extremely, etc.)
- **Exclamations**: Count of '!' marks
- **Questions**: Count of '?' marks
- **Personal Pronouns**: I, we, you, etc. (often used in emotional appeals)

## Output Format

Results are provided as:
1. **Console output**: Formatted summary with scores and metrics
2. **CSV file**: Tabular data for all documents with all metrics

### CSV Columns

- `filename`: Document name
- `pathos_score`: Overall emotional appeal score (0-100)
- `word_count`, `sentence_count`: Basic statistics
- `vader_positive`, `vader_negative`, `vader_compound`: Sentiment scores
- `emotion_joy`, `emotion_anger`, etc.: AI-detected emotions
- `lexicon_fear`, `lexicon_joy`, etc.: Emotional word counts
- `intensifiers`, `exclamations`, `questions`: Rhetorical features

## How It Works

The analyzer uses multiple approaches to measure pathos:

1. **VADER Sentiment Analysis**: Measures overall emotional intensity and valence
2. **Transformer Emotion Model**: Uses a fine-tuned RoBERTa model to detect specific emotions
3. **Emotional Lexicon**: Counts words associated with different emotions
4. **Rhetorical Analysis**: Detects intensifiers, exclamations, and other persuasive devices
5. **Pathos Scoring**: Combines all metrics into a single 0-100 score

## Requirements

- Python 3.8+
- Word documents in .docx format (not .doc)
- ~2GB RAM for transformer model
- Internet connection for first-time model download

## Performance

- **With transformer**: ~2-5 seconds per document (more accurate)
- **Without transformer**: ~0.5-1 second per document (faster)

## Tips

- Place your Word documents in a `documents/` folder for easy batch processing
- Use `--no-transformer` flag for quick analysis of many documents
- Export to CSV for further analysis in Excel, R, or Python
- The transformer model downloads automatically on first use (~500MB)

## Troubleshooting

**"No module named X"**: Run `pip install -r requirements.txt`

**Model download fails**: Check internet connection; model auto-downloads on first use

**"Empty document" warning**: Check that .docx file contains text

**Out of memory**: Use `--no-transformer` flag for lower memory usage

## Example Output

```
==============================================================
PATHOS RHETORIC ANALYSIS: martin_luther_king_speech.docx
==============================================================

📊 Document Statistics:
  Words: 1542
  Sentences: 68

🎯 Overall Pathos Score: 78.4/100
  ➜ VERY HIGH emotional appeal

💭 Sentiment Analysis (VADER):
  Positive: 0.156
  Negative: 0.042
  Compound: 0.892

😊 Emotion Detection (AI Model):
  Joy: 0.658
  Hope: 0.512
  Neutral: 0.234

📖 Emotional Word Counts:
  Hope: 23
  Joy: 12
  Fear: 3

🎭 Rhetorical Features:
  Intensifiers: 18
  Exclamation marks: 5
  Personal pronouns: 87
==============================================================
```

## Contributing

This is a research tool for analyzing rhetorical pathos. Feel free to:
- Add more emotional word categories
- Improve the pathos scoring algorithm
- Add additional rhetorical features
- Suggest better emotion detection models

## License

MIT License - Feel free to use for research and analysis
