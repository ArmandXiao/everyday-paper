#!/bin/bash

# Everyday Paper Project Setup and Test Script
set -e

echo "🚀 Setting up Everyday Paper project..."
echo "=" * 50

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

# Check if Claude CLI is available
echo "🔍 Checking Claude CLI availability..."
if command -v claude &> /dev/null; then
    echo "✅ Claude CLI found: $(claude --version 2>/dev/null || echo 'version check failed')"
else
    echo "⚠️  Claude CLI not found. Please install Claude Code CLI first."
    echo "   Visit: https://claude.com/claude-code for installation instructions"
fi

# Check Docker and Docker Compose
echo "🐳 Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker found: $(docker --version)"
echo "✅ Docker Compose found: $(docker-compose --version)"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
else
    echo "✅ .env file already exists"
fi

# Start the services
echo "🚀 Starting services with Docker Compose..."
docker-compose down --remove-orphans 2>/dev/null || true
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are healthy
echo "🔍 Checking service health..."

# Check database
if docker-compose exec -T db pg_isready -U postgres >/dev/null 2>&1; then
    echo "✅ PostgreSQL is ready"
else
    echo "❌ PostgreSQL is not ready"
fi

# Check Redis
if docker-compose exec -T redis redis-cli ping >/dev/null 2>&1; then
    echo "✅ Redis is ready"
else
    echo "❌ Redis is not ready"
fi

# Check backend
echo "🔍 Checking backend API..."
sleep 5  # Give backend more time to start

if curl -f http://localhost:8000/health >/dev/null 2>&1; then
    echo "✅ Backend API is ready"
else
    echo "❌ Backend API is not responding"
    echo "📋 Backend logs:"
    docker-compose logs --tail=20 backend
fi

# Initialize database
echo "🗃️  Initializing database..."
if docker-compose exec -T backend python init_db.py; then
    echo "✅ Database initialized successfully"
else
    echo "⚠️  Database initialization failed or already completed"
fi

# Check frontend
echo "🔍 Checking frontend..."
if curl -f http://localhost:3000 >/dev/null 2>&1; then
    echo "✅ Frontend is ready"
else
    echo "❌ Frontend is not ready"
    echo "📋 Frontend logs:"
    docker-compose logs --tail=20 frontend
fi

echo ""
echo "🎉 Setup completed!"
echo ""
echo "📍 Access the application:"
echo "   🌐 Frontend: http://localhost:3000"
echo "   📚 API Docs: http://localhost:8000/docs"
echo "   🔧 Admin: login with admin/admin123"
echo ""
echo "📋 Useful commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart: docker-compose restart"
echo "   Test Claude CLI: docker-compose exec backend python test_claude_integration.py"
echo ""
echo "🔧 If you encounter issues:"
echo "   1. Make sure Claude CLI is installed and configured"
echo "   2. Check Docker service status"
echo "   3. Review logs with: docker-compose logs [service-name]"
echo ""

# Test Claude CLI integration if possible
echo "🧪 Testing Claude CLI integration..."
if docker-compose exec -T backend python test_claude_integration.py 2>/dev/null; then
    echo "✅ Claude CLI integration test passed"
else
    echo "⚠️  Claude CLI integration test failed - this is expected if Claude CLI is not configured"
    echo "   The system will work without it, but AI features will be limited"
fi

echo ""
echo "🚀 Everyday Paper is ready to use!"
echo "   Open http://localhost:3000 in your browser to get started"