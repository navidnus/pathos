"""
Example Usage of Pathos Analyzer
Demonstrates different ways to use the pathos rhetoric analyzer
"""

from pathos_analyzer import PathosAnalyzer
import pandas as pd


def example_single_file():
    """Example: Analyze a single Word document"""
    print("="*60)
    print("EXAMPLE 1: Single File Analysis")
    print("="*60)

    # Initialize analyzer
    analyzer = PathosAnalyzer(use_transformer=True)

    # Analyze a document
    results = analyzer.analyze_document('documents/sample.docx')

    # Print detailed summary
    analyzer.print_summary(results)

    # Access specific metrics
    print(f"Pathos Score: {results['pathos_score']:.1f}")
    print(f"Emotional Intensity: {abs(results['vader_compound']):.3f}")


def example_directory():
    """Example: Analyze all documents in a directory"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Directory Analysis")
    print("="*60)

    # Initialize analyzer
    analyzer = PathosAnalyzer(use_transformer=True)

    # Analyze all .docx files in directory
    df = analyzer.analyze_directory('documents/', output_csv='results.csv')

    # Display results
    if not df.empty:
        print("\nResults DataFrame:")
        print(df[['filename', 'pathos_score', 'vader_compound', 'word_count']].to_string())

        # Sort by pathos score
        print("\n\nDocuments ranked by emotional appeal:")
        ranked = df.sort_values('pathos_score', ascending=False)
        for idx, row in ranked.iterrows():
            print(f"  {row['filename']}: {row['pathos_score']:.1f}/100")


def example_fast_analysis():
    """Example: Fast analysis without transformer model"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Fast Analysis (No Transformer)")
    print("="*60)

    # Initialize analyzer without transformer (faster)
    analyzer = PathosAnalyzer(use_transformer=False)

    # Analyze documents
    df = analyzer.analyze_directory('documents/')

    if not df.empty:
        print(f"\nProcessed {len(df)} documents quickly")
        print(f"Average pathos score: {df['pathos_score'].mean():.1f}")


def example_comparison():
    """Example: Compare emotional appeal across documents"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Comparative Analysis")
    print("="*60)

    analyzer = PathosAnalyzer(use_transformer=True)
    df = analyzer.analyze_directory('documents/')

    if not df.empty:
        # Compare emotional categories
        emotion_cols = [col for col in df.columns if col.startswith('lexicon_')]

        print("\nEmotional word usage by document:")
        print(df[['filename'] + emotion_cols].to_string())

        # Find most emotional document
        most_emotional = df.loc[df['pathos_score'].idxmax()]
        print(f"\nMost emotional document: {most_emotional['filename']}")
        print(f"Pathos score: {most_emotional['pathos_score']:.1f}")

        # Find most rational document
        least_emotional = df.loc[df['pathos_score'].idxmin()]
        print(f"\nMost rational document: {least_emotional['filename']}")
        print(f"Pathos score: {least_emotional['pathos_score']:.1f}")


def example_custom_analysis():
    """Example: Custom analysis and filtering"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Custom Analysis")
    print("="*60)

    analyzer = PathosAnalyzer(use_transformer=True)
    df = analyzer.analyze_directory('documents/')

    if not df.empty:
        # Filter high-pathos documents
        high_pathos = df[df['pathos_score'] > 50]
        print(f"\nDocuments with high emotional appeal (score > 50):")
        print(f"Found {len(high_pathos)} documents")

        # Analyze fear appeals
        fear_appeals = df[df['lexicon_fear'] > 0].sort_values('lexicon_fear', ascending=False)
        print(f"\nDocuments using fear appeals:")
        for idx, row in fear_appeals.iterrows():
            print(f"  {row['filename']}: {row['lexicon_fear']} fear words")

        # Analyze hope/optimism
        hope_appeals = df[df['lexicon_hope'] > 0].sort_values('lexicon_hope', ascending=False)
        print(f"\nDocuments using hope/optimism appeals:")
        for idx, row in hope_appeals.iterrows():
            print(f"  {row['filename']}: {row['lexicon_hope']} hope words")


if __name__ == '__main__':
    print("PATHOS ANALYZER - EXAMPLE USAGE\n")

    # Run examples (comment out ones you don't need)
    # example_single_file()
    example_directory()
    # example_fast_analysis()
    # example_comparison()
    # example_custom_analysis()

    print("\n✅ Examples completed!")
    print("\nTip: Uncomment different examples in this file to try different analyses")
