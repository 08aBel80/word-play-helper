# Georgian word tools

A web page that helps you build cryptic clues and word puzzles from Georgian word lists.
Everything runs in the browser; there is no server program and nothing to install.

## Tools

- **Anagram**: words with all the letters of your word
- **Contains**: words containing your word, optionally at the start or end
- **Hidden word**: word groups that hide your word across their borders, like i[s now man]datory

The page shows up to 500 results. The download has the full list, up to 1 million lines.

## Word files

Put a UTF-8 `.txt` file with one word per line in `data/`, and add its name to the list in
`data/files.json`. Commit and push both to update the website.
The Settings tab chooses which files are searched.

## Put it online

In the GitHub repository: Settings > Pages > Deploy from a branch > `main`, folder `/ (root)`.
