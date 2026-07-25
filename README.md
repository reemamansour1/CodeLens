# CodeLens

CodeLens is a local-first codebase assistant. It lets you index a local repository
and search it in plain English, returning the most relevant code snippets with exact
file paths and line-number citations.

```text
"Where are API requests made?"
             ↓
CodeLens finds the most relevant code
             ↓
src/components/MakeJobForm.tsx:81-160
```

CodeLens runs semantic search locally: it does not need a paid API key or
subscription.

## What it can do

| Command | What it does |
| --- | --- |
| `files` | Lists source files CodeLens can inspect. |
| `chunks` | Splits source code into citation-ready chunks. |
| `index` | Creates a local, meaning-based search index for a repository. |
| `search` | Finds code relevant to a natural-language question. |
| `ask` | Retrieves relevant code and asks a local Ollama model to explain it with citations. |

## Requirements

- Python 3.10 or newer
- Git (only needed if you clone this repository)
- Internet access on first setup to download the free embedding model
- [Ollama](https://ollama.com/download) and a local model for the `ask` command

## Install on a new computer

```bash
git clone <your-CodeLens-GitHub-URL>
cd codelens
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`source .venv/bin/activate` activates CodeLens' private Python environment so its
packages do not conflict with packages from other projects. You must run it again in
each new terminal session before using CodeLens.

## Use CodeLens

Run all commands from the cloned `codelens` folder while the virtual environment is
active.

### 1. See what CodeLens will read

```bash
python -m codelens.cli files /path/to/your/repository
```

CodeLens includes supported source files such as Python, JavaScript, TypeScript, Go,
Java, and Markdown. It skips dependency and generated-output directories such as
`.git`, `node_modules`, `.venv`, `dist`, `build`, and `gen`. Generated API clients
often contain repetitive boilerplate that can overwhelm your application code in
search results. Include them deliberately when needed:

```bash
python -m codelens.cli index /path/to/your/repository --include-generated
```

### 2. Inspect the chunks

```bash
python -m codelens.cli chunks /path/to/your/repository --chunk-lines 80
```

Each chunk stores the code itself plus its relative file path, language, and inclusive
line range. For example:

```text
--- Chunk 1: src/auth.py:1-80 [python] ---
```

### 3. Index the repository

```bash
python -m codelens.cli index /path/to/your/repository
```

This reads the repository, splits its source files into chunks, converts each chunk
into an embedding (numbers that represent meaning), and saves the result locally in
`data/index.json`. It never modifies the repository being indexed.

### 4. Search with a question

```bash
python -m codelens.cli search "Where are the API requests made?"
```

CodeLens converts the question into an embedding and compares it with the repository
chunks. It prints the five closest matches with a similarity score and citation. A
higher score means the question and chunk are more related in meaning.

### 5. Ask for a cited explanation

Install Ollama, then download the default free coding model once:

```bash
ollama run qwen2.5-coder:3b
```

After testing the model, exit its chat with `/bye`. Then ask CodeLens a question:

```bash
python -m codelens.cli ask /path/to/your/repository "How does authentication work?"
```

If the repository has not been indexed yet, `ask` indexes it first. CodeLens retrieves
the closest chunks, sends only those chunks and the question to Ollama running on your
computer, then prints its explanation plus source citations. Use `--model` to choose a
different installed Ollama model.

## How it works

```text
Repository
   ↓
Source-file loader
   ↓
Citation-ready code chunks
   ↓
Local embedding model (all-MiniLM-L6-v2)
   ↓
Local JSON index

Question
   ↓
Embedding model
   ↓
Similarity search
   ↓
Relevant code + path and line citations
```

CodeLens uses retrieval-augmented generation (RAG): it retrieves relevant source-code
evidence first, then sends only that evidence to a local Ollama model for explanation.
The CLI prints citations independently of the model response so every answer retains
its source locations.

## Future improvements

CodeLens is intentionally starting as a small, local CLI. The roadmap below shows how
it can grow into a fuller developer tool.

- **Smarter code chunking** — split code by functions, classes, and modules rather
  than fixed line counts.
- **Repository-aware indexing** — store a separate index for each repository and
  re-index only files that changed.
- **Generated-code controls** — exclude generated clients by default, while allowing
  a user to include folders such as `gen/` when needed.
- **GitHub URL support** — clone and index public repositories directly from a URL.
- **Stronger and configurable models** — let users select a local Ollama model based
  on their hardware, or optionally connect a hosted model provider for higher-quality
  answers.
- **Web UI** — build a browser-based interface for selecting a repository, asking
  questions, viewing source snippets, and opening cited files.
- **IDE/editor extension** — make CodeLens available directly in VS Code so a
  developer can ask about the open repository or selected code without leaving the
  editor.
- **Retrieval evaluation** — maintain a set of known codebase questions and measure
  whether the correct file appears in the top search results.
- **Production architecture** — support background indexing jobs, a vector database,
  authentication, and observability for a hosted multi-user version.

## Local data and privacy

CodeLens saves the index for the most recently indexed repository in `data/index.json`.
That file, the `.venv` folder, and downloaded models are intentionally excluded from
Git. A new user creates their own environment, downloads their own model, and indexes
their own repository.

## Development

```bash
python -m unittest discover -s tests -v
```
