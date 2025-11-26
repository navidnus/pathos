# Documents Folder

Place your Word documents (.docx files) here for analysis.

## Usage

1. Copy or move your .docx files into this folder
2. Run the analyzer:
   ```bash
   python pathos_analyzer.py documents/
   ```

## Tips

- Only .docx format is supported (not .doc)
- You can organize files in subdirectories if needed
- The analyzer will process all .docx files it finds
- Results can be exported to CSV for further analysis

## Example

If you have files like:
- speech1.docx
- speech2.docx
- article.docx

Simply run:
```bash
python pathos_analyzer.py documents/ --output results.csv
```

This will analyze all three files and save the results to `results.csv`.
