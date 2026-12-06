#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "🚀 Setting up Docker, Redis, and Scheduler"

# 1️⃣ Install Docker if not installed
if ! command -v docker &> /dev/null; then
    echo "🔧 Installing Docker..."
    brew install --cask docker
else
    echo "✅ Docker is already installed."
fi

# 2️⃣ Start Docker (macOS requires starting the app)
echo "🛠 Starting Docker..."
open -a Docker
sleep 10  # Give Docker time to start

# 3️⃣ Install Redis if not installed
if ! command -v redis-server &> /dev/null; then
    echo "🔧 Installing Redis..."
    brew install redis
else
    echo "✅ Redis is already installed."
fi

# 4️⃣ Start Redis
echo "🚀 Starting Redis server..."
brew services start redis
sleep 3  # Wait a few seconds for Redis to be ready

# 5️⃣ Verify Redis is running
if ! redis-cli ping | grep -q "PONG"; then
    echo "❌ Redis did not start properly. Exiting..."
    exit 1
fi
echo "✅ Redis is running."

# 6️⃣ Build Docker image for scheduler
echo "🐳 Building Docker image: my_scheduler_image..."
docker build -t my_scheduler_image .

# 7️⃣ Test running the Docker image
echo "🚀 Running a test container..."
docker run --rm my_scheduler_image

echo "✅ Setup complete! Docker, Redis, and the Scheduler are running."
