# Contributing

Contributions must preserve the fail-closed security contract.

1. Open an issue for behavioral or schema changes before implementation.
2. Never add credentials, raw captured content, signing material, local paths, or
   production authority receipts to fixtures.
3. Add a failing regression before changing validation, trust, signing, or file I/O.
4. Run:

   ```bash
   python -m pip install -e ".[dev]"
   python -m ruff check .
   python -m ruff format --check .
   python -m pytest
   python -m build
   python -m twine check dist/*
   ```

5. Document security-relevant compatibility changes in `CHANGELOG.md` and both
   README files.

Do not use a public issue for a suspected vulnerability; follow `SECURITY.md`.
