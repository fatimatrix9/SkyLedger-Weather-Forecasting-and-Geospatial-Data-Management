# Railway Deployment Guide

This guide will help you deploy your Weather App to Railway.

## Prerequisites

1. A Railway account (sign up at [railway.app](https://railway.app))
2. Your code pushed to GitHub (already done!)

## Deployment Steps

### 1. Connect GitHub Repository

1. Go to [Railway Dashboard](https://railway.app/dashboard)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your `Weather-app` repository
5. Select the `main` branch

### 2. Configure Environment Variables

Railway will automatically detect this is a Python project. You may need to set these environment variables:

- `DATABASE_URL`: Railway will provide this automatically if you add a PostgreSQL database
- `PORT`: Railway sets this automatically

### 3. Add PostgreSQL Database (Recommended)

1. In your Railway project, click "New"
2. Select "Database" → "PostgreSQL"
3. Railway will automatically connect it to your app
4. The `DATABASE_URL` will be automatically set

### 4. Deploy

1. Railway will automatically build and deploy your app
2. Monitor the build logs for any issues
3. Once deployed, you'll get a public URL

### 5. Access Your App

Your app will be available at the URL provided by Railway (e.g., `https://your-app-name.railway.app`)

## File Structure for Railway

- `Procfile`: Tells Railway how to run the app
- `runtime.txt`: Specifies Python version
- `railway.json`: Railway-specific configuration
- `backend/`: Contains your FastAPI application

## Troubleshooting

- Check Railway build logs for errors
- Ensure all dependencies are in `requirements.txt`
- Verify database connection if using PostgreSQL
- Check that the `PORT` environment variable is being used

## Local Development

For local development, the app will still use SQLite. Railway deployment will use PostgreSQL if available.
