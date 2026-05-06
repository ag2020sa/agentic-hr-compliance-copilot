# GitHub Upload Guide

Repository name:

```text
agentic-hr-compliance-copilot
```

Important: do not create the GitHub repository with a README, `.gitignore`, or license if these files already exist locally. Creating those files on GitHub first can cause avoidable merge conflicts.

## Local Commands

Run these commands from the project root:

```bash
git init
git branch -M main
git status
git add .
git commit -m "Add Arabic-first agentic HR compliance copilot MVP"
git remote add origin https://github.com/YOUR_USERNAME/agentic-hr-compliance-copilot.git
git push -u origin main
```

## If A Remote Already Exists

```bash
git remote -v
git remote set-url origin https://github.com/YOUR_USERNAME/agentic-hr-compliance-copilot.git
git push -u origin main
```

## If Git Asks For Your Identity

Set your real GitHub name/email locally for this repository, then commit:

```bash
git config user.name "Ahmed Alghuraymil"
git config user.email "YOUR_GITHUB_EMAIL_OR_NOREPLY_EMAIL"
git commit -m "Add Arabic-first agentic HR compliance copilot MVP"
```

## Before Pushing

Recommended final local checks:

```bash
cd backend && pytest -q
cd backend && python3 scripts/run_eval.py
cd ..
make final-check
make portfolio-check
git status
```

## Honest Repository Positioning

- This is a portfolio MVP, not a production system.
- This project does not provide legal advice.
- Retrieval is keyword-based, not vector-based.
- Qdrant is provisioned only and is not used in the verified live workflow.
- Redis is provisioned only and is not used in the verified live workflow.
- HRIS, payroll, approval, notifications, analytics, and document systems are simulated.
