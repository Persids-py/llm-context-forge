# LLM Context Forge

LLM Context Forge is a small Python CLI that turns source files, docs, and notes into a clean context bundle for large language models. It estimates token usage, redacts common secrets, skips noisy folders, and can emit either Markdown or JSON.

It is useful when you want to ask an LLM about a codebase without manually copying files or accidentally pasting credentials.

## Features

- Packs one or more paths into a single prompt-ready context bundle.
- Estimates token usage with a simple, deterministic heuristic.
- Redacts common API keys, passwords, bearer tokens, and cloud credentials by default.
- Skips binary files and common build/cache directories.
- Supports glob-style include and exclude filters.
- Emits readable Markdown or machine-friendly JSON.
- Runs with no runtime dependencies.

## Quick Start

```bash
python -m pip install -e .
context-forge . --max-tokens 12000 --output context.md
```

Preview a small bundle in the terminal:

```bash
context-forge src README.md --max-tokens 4000
```

Create JSON for another tool:

```bash
context-forge . --format json --output context.json
```

## Example Output

````markdown
# LLM Context Bundle

- Source paths: `.`
- Included files: 3
- Estimated tokens: 842

## File: README.md

```text
...
```
````

## CLI Reference

```text
usage: context-forge [-h] [--max-tokens MAX_TOKENS] [--include PATTERN]
                     [--exclude PATTERN] [--format {markdown,json}]
                     [--output PATH] [--no-redact] [--show-skipped]
                     [paths ...]
```

Common options:

- `paths`: Files or directories to pack. Defaults to the current directory.
- `--max-tokens`: Stop adding files when the bundle reaches this token budget.
- `--include`: Add only files matching a glob pattern. Can be used multiple times.
- `--exclude`: Skip files matching a glob pattern. Can be used multiple times.
- `--format`: Choose `markdown` or `json`.
- `--output`: Write the bundle to a file.
- `--no-redact`: Keep original text. Use only when you are sure the inputs are safe.
- `--show-skipped`: Include skipped files and reasons in the footer or JSON.

## Redaction

The redactor catches common patterns such as:

- OpenAI-style API keys.
- GitHub personal access tokens.
- AWS access key IDs.
- Bearer tokens.
- `password=...`, `api_key=...`, `secret=...`, and similar assignments.

Redaction is intentionally conservative. Review generated bundles before sharing them publicly or sending them to third-party services.

## Development

Run tests:

```bash
python -m unittest discover -s tests
```

Run the CLI locally:

```bash
python -m llm_context_forge --help
```

## Roadmap

- Optional tokenizer integrations for provider-specific estimates.
- `.gitignore` parsing.
- Config file support for repeated project-specific packing.
- HTML report output with file-level token charts.
- GitHub Action that uploads context bundles as workflow artifacts.

## Contributing

Issues and pull requests are welcome. Please see [CONTRIBUTING.md](CONTRIBUTING.md) for the lightweight project workflow.

## License

MIT
