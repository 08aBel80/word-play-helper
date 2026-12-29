# Georgian clue tools

Helps you build cryptic clues and word puzzles from a list of about 143,000 Georgian words.
Needs only Python 3.9 or newer; there is nothing to install.

## Start

    cd ~/Documents/words
    python3 -m clues

Then open http://localhost:8000. Ctrl+C stops it. Use `--port 9000` if 8000 is busy.

## Tools

- **Prime letters**: word groups that spell your text at letters 2, 3, 5, 7, 11...
- **Anagram**: words with all the letters of your word
- **Contains**: words containing your word, optionally at the start or end
- **Hidden word**: word groups that hide your word across their borders, like i[s now man]datory
- **Decode primes**: reads the text back from a prime letters group

## Your own word files

Put a UTF-8 `.txt` file with one word per line in `data/`. It is used straight away.
The **Settings** tab lists the files, and you can untick the ones you don't want searched.

The page shows up to 500 results. The download link gives the full list, up to 5 million lines.
