from extract_middle_column import extract_middle_column_sentences, separate_files_by_decade
from pathlib import Path

# Test with your COHA folder
result = separate_files_by_decade("COHA/TaggedTexts")
output_dir = Path("period_sentences")
output_dir.mkdir(exist_ok=True)

# Print the grouped files
# period = [file1, file2, ...]
for period, files in sorted(result.items()):
    print(f"\n{period}: {len(files)} files")
    output_file = output_dir / f"{period}.txt"
    for file in files:
        sentences = extract_middle_column_sentences(str(file))
        
        with output_file.open("a", encoding="utf-8") as f:
            for sentence in sentences:
                if len(sentence) < 2:
                    continue  # Skip sentences with fewer than 2 words  
                f.write(" ".join(sentence) + "\n")





