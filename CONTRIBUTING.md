# Contributing to QuickBite

Thank you for contributing to QuickBite!

## Branching & Pull Requests

- `main` is the primary base branch. Create feature branches from `main` (e.g., `feat/kitchen-priority`, `fix/coupon-cap`).
- Ensure all backend Pytest tests, frontend Vitest tests, `ruff check`, and TypeScript `tsc -b` pass before opening a pull request.
- Keep business logic inside `services.py` rather than views or serializers.
- Add unit and API tests for every new endpoint or permission rule.
