# Contributing

Thanks for taking a look at LLM Context Forge.

## Local Setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Pull Request Checklist

- Keep runtime dependencies optional unless they unlock a major workflow.
- Add or update tests for behavior changes.
- Update the README when CLI behavior changes.
- Avoid committing generated context bundles or local secrets.

## Good First Issues

- Add more redaction patterns with tests.
- Improve token estimation documentation.
- Add config file support.
- Add `.gitignore` parsing while keeping behavior predictable.

