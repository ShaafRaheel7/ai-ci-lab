# ai-ci-lab: AI-Enabled CI Pipeline

A CI pipeline that uses machine learning to decide how risky a code change is, detect flaky tests, and block performance regressions before merge.

Built with Python, scikit-learn, pytest, GitHub Actions and Jenkins.

## What it does

| Feature | Description |
|---|---|
| **Change-risk model** | A scikit-learn classifier scores each commit/PR as low or high risk from features like files changed, lines added/removed and past failures. |
| **Flaky test detection** | Re-runs tests and flags the ones that pass and fail on the same code, so they don't block merges unfairly. |
| **Performance gate** | Fails the pipeline if runtime exceeds a set threshold versus the baseline. |
| **CI automation** | The same checks run on every push/PR through GitHub Actions and Jenkins. |

## How it works

```
push / PR
   |
   v
[ pytest ] --> [ flaky-test check ] --> [ risk model ] --> [ perf gate ] --> pass / fail
```

1. CI triggers on a push or pull request.
2. Tests run with pytest, with failures re-run to spot flaky ones.
3. Change features are extracted and passed to the trained risk model.
4. The performance gate compares runtime to the baseline.
5. The pipeline passes or fails with a short report.

## Project structure

```
ai-ci-lab/
├── .github/workflows/   # GitHub Actions pipeline
├── Jenkinsfile          # Jenkins pipeline
├── src/                 # risk model, flaky detector, perf gate
├── tests/               # pytest tests
├── requirements.txt
└── README.md
```

> Adjust this tree to match your actual folders.

## Getting started

```bash
git clone https://github.com/ShaafReel7/ai-ci-lab.git
cd ai-ci-lab
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest
```

To train / run the risk model:

```bash
python src/<your_script>.py
```

## Results

- Risk model: [accuracy / precision / recall, or what it flagged]
- Flaky tests detected: [number or example]
- Performance gate: [threshold used and an example pass/fail]

Add a screenshot of a passing GitHub Actions run here:

`![CI run](docs/ci-run.png)`

## Tech stack

Python, scikit-learn, pytest, GitHub Actions, Jenkins, Docker

## What I learned

- Turning CI signals (history, diffs, test results) into ML features
- Handling flaky tests so they don't hide real failures
- Gating merges on both quality and performance

## Author

Shaaf Raheel | [GitHub](https://github.com/ShaafReel7) | [Portfolio](https://shaafr.vercel.app)
