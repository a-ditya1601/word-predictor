input_files = [
    "dialogues_text.txt",
    "en_train_human.txt",
]

text = ""
for filepath in input_files:
    with open(filepath, "r", encoding="utf-8") as infile:
        text += infile.read() + "\n"

# 1. Turn __eou__ into a newline so each dialogue turn is on its own line
text = text.replace("__eou__", "\n")

# 2. Fix spaced curly apostrophes (e.g., "Don ’ t" -> "Don't", "I ’ m" -> "I'm")
text = text.replace(" ’ ", "'").replace("’", "'")
text = text.replace(" ' ", "'")

# 3. Remove extra spaces and blank lines
clean_lines = []
for line in text.splitlines():
    line = " ".join(line.split())
    if line:
        clean_lines.append(line)

with open("corpus.txt", "w", encoding="utf-8") as outfile:
    outfile.write("\n".join(clean_lines))

print(f"Done! Wrote {len(clean_lines)} clean lines to corpus.txt.")