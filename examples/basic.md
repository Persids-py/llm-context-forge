# Basic Usage Example

Generate a compact bundle for a Python package:

```bash
context-forge src tests README.md --max-tokens 6000 --output context.md
```

Generate a JSON bundle for automation:

```bash
context-forge . --include "*.py" --format json --output context.json
```

