#!/usr/bin/env bash
set -euo pipefail

if ! command -v railway >/dev/null 2>&1; then
  echo "railway CLI missing. Install: npm i -g @railway/cli"
  exit 1
fi

if ! command -v vercel >/dev/null 2>&1; then
  echo "vercel CLI missing. Install: npm i -g vercel"
  exit 1
fi

echo "Deploying backend (Railway)..."
railway up --service adaptiva-backend

echo "Deploying frontend (Vercel)..."
(
  cd frontend
  vercel --prod --yes
)

echo "Deployment complete. Configure DNS:"
echo "  app.adaptiva.ai -> Vercel project domain"
echo "  api.adaptiva.ai -> Railway service domain"
