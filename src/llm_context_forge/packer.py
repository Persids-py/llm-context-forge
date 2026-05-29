from __future__ import annotations

import fnmatch
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .redaction import redact_text
from .tokenizer import estimate_tokens

DEFAULT_EXCLUDES = (
    ".git/**",
    ".hg/**",
    ".svn/**",
    ".venv/**",
    "venv/**",
    "env/**",
    "__pycache__/**",
    ".pytest_cache/**",
    ".mypy_cache/**",
    ".ruff_cache/**",
    "node_modules/**",
    "dist/**",
    "build/**",
    "*.pyc",
    "*.pyo",
    "*.png",
    "*.jpg",
    "*.jpeg",
    "*.gif",
    "*.webp",
    "*.pdf",
    "*.zip",
    "*.tar",
    "*.gz",
)


@dataclass(frozen=True)
class PackOptions:
    max_tokens: int = 8_000
    include: tuple[str, ...] = ()
    exclude: tuple[str, ...] = DEFAULT_EXCLUDES
    redact: bool = True
    show_skipped: bool = False


@dataclass(frozen=True)
class PackedFile:
    path: str
    tokens: int
    characters: int
    content: str


@dataclass(frozen=True)
class SkippedFile:
    path: str
    reason: str


@dataclass
class PackResult:
    source_paths: list[str]
    files: list[PackedFile] = field(default_factory=list)
    skipped: list[SkippedFile] = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return sum(file.tokens for file in self.files)

    @property
    def total_characters(self) -> int:
        return sum(file.characters for file in self.files)

    def to_markdown(self, *, show_skipped: bool = False) -> str:
        lines = [
            "# LLM Context Bundle",
            "",
            f"- Source paths: {', '.join(f'`{path}`' for path in self.source_paths)}",
            f"- Included files: {len(self.files)}",
            f"- Estimated tokens: {self.total_tokens}",
            "",
        ]

        for file in self.files:
            lines.extend(
                [
                    f"## File: {file.path}",
                    "",
                    f"- Estimated tokens: {file.tokens}",
                    f"- Characters: {file.characters}",
                    "",
                    "```text",
                    file.content.rstrip(),
                    "```",
                    "",
                ]
            )

        if show_skipped and self.skipped:
            lines.extend(["## Skipped Files", ""])
            for skipped in self.skipped:
                lines.append(f"- `{skipped.path}`: {skipped.reason}")
            lines.append("")

        return "\n".join(lines).rstrip() + "\n"

    def to_json(self, *, show_skipped: bool = False) -> str:
        payload: dict[str, object] = {
            "source_paths": self.source_paths,
            "included_files": len(self.files),
            "estimated_tokens": self.total_tokens,
            "total_characters": self.total_characters,
            "files": [
                {
                    "path": file.path,
                    "tokens": file.tokens,
                    "characters": file.characters,
                    "content": file.content,
                }
                for file in self.files
            ],
        }
        if show_skipped:
            payload["skipped"] = [
                {"path": skipped.path, "reason": skipped.reason} for skipped in self.skipped
            ]
        return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def pack_paths(paths: Iterable[str | Path], options: PackOptions | None = None) -> PackResult:
    opts = options or PackOptions()
    resolved_paths = [Path(path) for path in paths] or [Path(".")]
    result = PackResult(source_paths=[str(path) for path in resolved_paths])

    for file_path in _iter_files(resolved_paths):
        display_path = _display_path(file_path)

        if _matches_any(display_path, opts.exclude):
            result.skipped.append(SkippedFile(display_path, "excluded by pattern"))
            continue
        if opts.include and not _matches_any(display_path, opts.include):
            result.skipped.append(SkippedFile(display_path, "does not match include pattern"))
            continue

        content = _read_text(file_path)
        if content is None:
            result.skipped.append(SkippedFile(display_path, "binary or unreadable"))
            continue

        if opts.redact:
            content = redact_text(content)

        tokens = estimate_tokens(content)
        if result.total_tokens + tokens > opts.max_tokens:
            result.skipped.append(SkippedFile(display_path, "token budget exceeded"))
            continue

        result.files.append(
            PackedFile(
                path=display_path,
                tokens=tokens,
                characters=len(content),
                content=content,
            )
        )

    return result


def _iter_files(paths: Iterable[Path]) -> Iterable[Path]:
    seen: set[Path] = set()
    for path in paths:
        if path.is_file():
            candidates = [path]
        elif path.is_dir():
            candidates = sorted(candidate for candidate in path.rglob("*") if candidate.is_file())
        else:
            continue

        for candidate in candidates:
            resolved = candidate.resolve()
            if resolved not in seen:
                seen.add(resolved)
                yield candidate


def _read_text(path: Path) -> str | None:
    try:
        raw = path.read_bytes()
    except OSError:
        return None

    if b"\x00" in raw:
        return None

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            return None

    return text.replace("\r\n", "\n").replace("\r", "\n")


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _matches_any(path: str, patterns: Iterable[str]) -> bool:
    normalized = path.replace("\\", "/")
    return any(fnmatch.fnmatch(normalized, pattern) for pattern in patterns)
