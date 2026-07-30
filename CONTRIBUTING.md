# Contributing to ResearchOS

First off, thank you for considering contributing to ResearchOS!

## Setup

1. Fork the repository on GitHub.
2. Clone your fork locally.
3. Follow the `Installation` guide in the `README.md` to set up your local development environment.
4. Install pre-commit hooks (if configured).

## Branch Strategy

- `main`: The stable development branch.
- Feature branches should be branched off `main` and named descriptively (e.g., `feature/add-neo4j-integration`, `fix/login-bug`).

## Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `style:` for formatting, missing semicolons, etc.
- `refactor:` for code refactoring
- `test:` for adding or modifying tests
- `chore:` for updating build tasks, package managers, etc.

## Pull Requests

1. Create a descriptive PR title matching the commit convention.
2. Fill out the PR template completely.
3. Ensure all tests (`pytest`) and linters (`ruff`, `eslint`) pass before requesting a review.
4. Request review from a core maintainer.

## Coding Standards

- **Python**: Follow PEP-8. Use `ruff` for formatting and linting.
- **TypeScript**: Follow Next.js/React standard patterns. Use `eslint`.

## Issue Templates

Please use the provided GitHub Issue templates when filing Bugs or Feature Requests. Provide as much reproducible context as possible.
