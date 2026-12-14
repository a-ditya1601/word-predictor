import json
import os

class MarkovPredictor:
    def __init__(self):
        self.quadgrams = {}    
        self.trigrams = {}
        self.bigrams = {}
        self.user_sentences = []

    def _clean_text(self, text):
        cleaned = ""
        for char in text.lower():
            if char.isalpha() or char.isspace() or char == "'":
                cleaned += char
        return cleaned.split()
    
    def train_from_text(self, text, is_user_input=False):
        if is_user_input and len(self._clean_text(text)) >= 2:
            self.user_sentences.append(text)
        for line in text.splitlines():
            words = self._clean_text(line)
            for i in range(len(words) - 1):
                state = (words[i],)
                next_word = words[i + 1]
                self._add_transition(self.bigrams, state, next_word)
            for i in range(len(words) - 2):
                state = (words[i], words[i + 1])
                next_word = words[i + 2]
                self._add_transition(self.trigrams, state, next_word)
            for i in range(len(words) - 3):
                state = (words[i], words[i + 1], words[i + 2])
                next_word = words[i + 3]
                self._add_transition(self.quadgrams, state, next_word)

    def train_from_file(self, filepath):
        with open(filepath, "r", encoding="utf-8") as file:
            text = file.read()
        self.train_from_text(text)
        
    def _add_transition(self, table, state, next_word):
        if state not in table:
            table[state] = {}
        if next_word not in table[state]:
            table[state][next_word] = 0
        table[state][next_word] += 1

    def _get_file_signature(self, filepath):
        # Combines file size (bytes) and last-modified timestamp
        size = os.path.getsize(filepath)
        modified_time = os.path.getmtime(filepath)
        return f"{size}_{modified_time}"

    def save_model(self, model_path, corpus_path):
        # JSON only allows string keys, so convert tuples like ("in", "the") -> "in the"
        data = {
            "corpus_signature": self._get_file_signature(corpus_path),
            "user_sentences": self.user_sentences,
            "bigrams": {" ".join(state): counts for state, counts in self.bigrams.items()},
            "trigrams": {" ".join(state): counts for state, counts in self.trigrams.items()},
            "quadgrams": {" ".join(state): counts for state, counts in self.quadgrams.items()},
        }
        with open(model_path, "w", encoding="utf-8") as file:
            json.dump(data, file)

    def load_or_train(self, model_path, corpus_path):
        current_sig = self._get_file_signature(corpus_path)

        if os.path.exists(model_path):
            with open(model_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.user_sentences = data.get("user_sentences", [])

            # If corpus.txt hasn't changed, load directly from JSON
            if data.get("corpus_signature") == current_sig and "quadgrams" in data:
                self.bigrams = {tuple(k.split()): v for k, v in data["bigrams"].items()}
                self.trigrams = {tuple(k.split()): v for k, v in data["trigrams"].items()}
                self.quadgrams = {tuple(k.split()): v for k, v in data["quadgrams"].items()}
                print("Loaded saved model instantly (corpus.txt unchanged).")
                return
            else:
                print("Changes detected in corpus.txt! Re-training...")
        else:
            print("No saved model found. Training from corpus.txt...")

        # Rebuild cleanly from corpus.txt + replay saved user sentences
        self.bigrams = {}
        self.trigrams = {}
        self.quadgrams = {}
        self.train_from_file(corpus_path)

        for sentence in self.user_sentences:
            self.train_from_text(sentence, is_user_input=False)

        self.save_model(model_path, corpus_path)
        print("Model trained and saved to", model_path)

    def predict(self, phrase, top_k=3):
        words = self._clean_text(phrase)
        if not words:
            return []
        candidates = {}
        # 1. Try quadgram using the last 3 words
        if len(words) >= 3:
            state = (words[-3], words[-2], words[-1])
            if state in self.quadgrams:
                candidates = self.quadgrams[state]
        # 2. Back off to trigram using the last 2 words
        if not candidates and len(words) >= 2:
            state = (words[-2], words[-1])
            if state in self.trigrams:
                candidates = self.trigrams[state]
        # 3. Back off to bigram using the last 1 word
        if not candidates:
            state = (words[-1],)
            if state in self.bigrams:
                candidates = self.bigrams[state]
        if not candidates:
            return []
        total_count = sum(candidates.values())
        ranked = sorted(candidates.items(), key=lambda item: item[1], reverse=True)
        predictions = []
        for word, count in ranked[:top_k]:
            probability = round((count / total_count) * 100, 1)
            predictions.append((word, probability))
        return predictions

if __name__ == "__main__":
    CORPUS_FILE = "corpus.txt"
    MODEL_FILE = "model.json"
    
    model = MarkovPredictor()
    model.load_or_train(MODEL_FILE, CORPUS_FILE)
    print("Ready! Type a phrase (or 'quit' to save and exit).")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() == "quit":
            model.save_model(MODEL_FILE, CORPUS_FILE)
            print("Personal learning saved. Goodbye!")
            break
        # 1. Predict based on what you typed
        suggestions = model.predict(user_input, top_k=3)
        if not suggestions:
            print("Suggestions: (no match found)")
        else:
            formatted = [f"{word} ({prob}%)" for word, prob in suggestions]
            print("Suggestions:", " | ".join(formatted))
        # 2. Learn from what you just typed
        model.train_from_text(user_input, is_user_input=True)
