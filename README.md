# Word Predictor

A command-line next-word predictor built with a variable-order Markov model. It uses bigram, trigram, and quadgram frequencies, backing off to shorter word sequences when needed, and shows the top suggestions with their relative frequencies.

## Requirements

- Python 3
- No third-party packages

## Getting started

Run these commands from the project directory:

```bash
python predictor.py
```

Type a phrase to see up to three next-word suggestions. Enter `quit` to save the model and exit. The predictor also learns from the text entered during a session.

The saved `model.json` is loaded when it matches the current `corpus.txt`. If the corpus has changed, the model is rebuilt from the corpus and saved user sentences.

## Rebuild the corpus

The source text files `dialogues_text.txt` and `en_train_human.txt` are combined and cleaned to create `corpus.txt`. To regenerate it, run:

```bash
python clean_data.py
```

Then start the predictor with `python predictor.py`.
