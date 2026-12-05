# FinPact

FinPact is a Flask web app for tracking personal spending, splitting shared bills, setting category budgets, and viewing spending analytics. It follows an MVC structure for CSAI 203 at Zewail City.

## Team

| Member | ID | Branch |
| --- | --- | --- |
| Mohammed Ayman Elboghdadi | 202300888 | `mohammed/accounts-history` |
| Jumana Mostafa Kamel | 202400369 | `jumana/personal-expenses` |
| Haneen Abd El-Karim Mohamed | 202401620 | `haneen/shared-expenses` |

## Setup

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set your local database URL and secret key.
4. From `src/`, start the app with HTTPS:

   ```bash
   flask --app app run --cert=adhoc
   ```

5. Open `https://127.0.0.1:5000` and accept the browser warning for the local development certificate.

## Tests

Run `pytest` from the repository root.

## Project documents

The SRS, SDS, Phase 4 report, and diagram links belong in [docs/](docs/). Deployment instructions belong in [deployment/](deployment/).
