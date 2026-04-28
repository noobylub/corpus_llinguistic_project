from pathlib import Path
from typing import List
from stopwords import stopwords

# We extract the middle column, the lemmatised version of the word 
def extract_middle_column_words(file_path: str) -> List[str]:
    """Extract words from one file by flattening sentence-level extraction."""
    sentences = extract_middle_column_sentences(file_path)
    return [word for sentence in sentences for word in sentence]


def extract_middle_column_sentences(file_path: str) -> List[List[str]]:
    """
    Extract middle-column words grouped by sentences.
    A period token (".") closes the current sentence and starts a new one.
    """
    sentences: List[List[str]] = []
    current_sentence: List[str] = []
    
    # Robust path file handling: check multiple candidate locations for the file, 
    # Just in case the user provides a relative path or the file is in a different location than expected.
    requested = Path(file_path).expanduser()
    candidates = [requested]

    if not requested.is_absolute():
        candidates.append(Path.cwd() / requested)
        candidates.append(Path(__file__).resolve().parent / requested)

    path = next((candidate for candidate in candidates if candidate.is_file()), None)
    if path is None:
        tried = "\n".join(f"- {candidate}" for candidate in candidates)
        raise FileNotFoundError(
            "File not found. Checked these locations:\n"
            f"{tried}\n"
            "Tip: use a path like 'COHA/TaggedTexts/fic_1810_8641.txt'."
        )

    # Read tokens. and extract the middle columns, then split into sentence arrays using period as separator.
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            cols = line.rstrip("\r\n").split("\t")

            # Skip malformed lines that do not have at least two columns.
            if len(cols) < 2:
                continue

            middle = cols[1].strip()
            if middle == ".":
                if current_sentence:
                    sentences.append(current_sentence)
                    current_sentence = []
                continue

            if len(middle) > 2 and middle != "\x00" and middle not in stopwords:
                current_sentence.append(middle)

    if current_sentence:
        sentences.append(current_sentence)

    return sentences



def separate_files_by_decade(folder_path: str) -> dict:
    """Separate files into 50-year bins based on their filenames."""
    folder = Path(folder_path)
    period_files = {}

    if not folder.is_dir():
        raise NotADirectoryError(f"Not a valid directory: {folder_path}")

    for file_path in sorted(p for p in folder.glob("fic_*.txt") if p.is_file()):
        # Extract 50-year period from filename, e.g., 1810 -> 1800-1849.
        parts = file_path.stem.split("_")
        if len(parts) >= 2 and parts[0] == "fic":
            try:
                year = int(parts[1])
                period_start = (year // 50) * 50
                period_end = period_start + 49
                period_key = f"{period_start}-{period_end}"
                if period_key not in period_files:
                    period_files[period_key] = []
                period_files[period_key].append(file_path)
            except ValueError:
                continue  # Skip files that don't have a valid year

    return period_files


if __name__ == "__main__":
    # Example usage for a single file.
    base = Path(__file__).resolve().parent
    tagged_folders = [
        base / "COHA" / "TaggedTexts",
        base / "COHA (1)" / "TaggedTexts",
    ]
    tagged_folder = next((folder for folder in tagged_folders if folder.is_dir()), None)

    if tagged_folder is None:
        raise FileNotFoundError(
            "Could not find a TaggedTexts folder in either 'COHA/TaggedTexts' or 'COHA (1)/TaggedTexts'."
        )

    sample_file = next(iter(sorted(tagged_folder.glob("fic_*.txt"))), None)
    if sample_file is None:
        raise FileNotFoundError(f"No fic_*.txt files found in {tagged_folder}")


    
    file_path = str(sample_file)
    sentences = extract_middle_column_sentences(file_path)
    words = extract_middle_column_words(file_path)
    
    
    
    print(f"Extracted {len(sentences)} sentences from middle column in {file_path}.")
    for sentence in sentences:  
        if 'help' in sentence:
            print(sentence) 
    