# Drone Detection

Desktop and Telegram tools for detecting drones in images/videos using a Roboflow model, OpenCV frame processing and Pillow annotations.

## Features

- image detection with bounding boxes
- video frame processing
- processed video export
- Telegram bot interface for media processing
- desktop file-picker flow

## Tech Stack

Python, OpenCV, Pillow, Roboflow, pyTelegramBotAPI, tkinter

## Project Structure

- `.env.example`
- `.gitignore`
- `CHANGES_FOR_PUBLICATION.md`
- `content`
- `docs`
- `examples`
- `main.py`
- `PORTFOLIO.md`
- `README.md`
- `requirements.txt`
- `reset-demo.ps1`
- `run.ps1`
- `SCREENSHOTS.md`
- `scripts`
- `setup.ps1`
- `src`

## Quick Start

### Windows

1. Run `./setup.ps1`.
2. Fill `.env` with a fresh Telegram test bot token and any required service credentials.
3. Keep `DEMO_MODE=1` for portfolio screenshots.
4. Run `./run.ps1`.

## Environment Variables

- `DEMO_MODE`
- `TELEGRAM_BOT_TOKEN`
- `ROBOFLOW_API_KEY`

## Demo Mode

Demo mode disables real external side effects. Payment checks are treated as successful where payment flow exists, and production channel/admin sends are skipped or require a fresh configured target.

## Screenshots

See `SCREENSHOTS.md` for suggested screenshot scenarios.

## Security / Privacy

Production databases, logs, lock files, generated Excel exports, old Git history and hardcoded credentials were removed. Use only fresh credentials created for a demo bot.

## Project Status

needs credentials for real services.

## Historical Context

This is an older portfolio project. The public version keeps the original business logic and structure as much as possible; changes are limited to safety, local launch, demo mode and compatibility.
