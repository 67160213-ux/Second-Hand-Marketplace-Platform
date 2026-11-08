# Contributing to 2HandToYou

Thank you for your interest in contributing to 2HandToYou! We are dedicated to building a welcoming, transparent, and collaborative open-source community.

---

## 🧭 Code of Conduct
All contributors and maintainers must adhere to our [Code of Conduct](CODE_OF_CONDUCT.md). Please report any violations to conduct@2handtoyou.org.

---

## 🛠️ Development Workflow

### 1. Fork & Branch
- Fork the repository on GitHub.
- Create a topic branch:
  ```bash
  git checkout -b feature/your-feature-name
  # or
  git checkout -b fix/issue-description
  ```

### 2. Follow Clean Code Guidelines
- **Backend:** Follow PEP 8 and type hints. Run `ruff` and `mypy` before committing.
- **Frontend:** Follow TypeScript strict mode and Tailwind CSS design tokens.
- **AI Modules:** Implement all new intelligence features against `BaseAIProvider`. Do not hardcode vendor-specific APIs in domain business logic.
- **Tests:** Always include unit and integration tests covering your changes in `services/api/tests`.

### 3. Commit Convention
Use conventional commits:
- `feat(catalog): add geohash proximity filter`
- `fix(auth): prevent expired token reuse`
- `docs(api): document promptpay payment webhook`
- `test(ai): add perceptual hash benchmark suite`

### 4. Pull Request Checklist
- [ ] Code passes all existing tests (`pytest services/api/tests`).
- [ ] New functionality is covered by automated tests.
- [ ] Environment variables are documented in `.env.example`.
- [ ] Documentation has been updated.

