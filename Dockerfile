FROM ubuntu:22.04

# Avoid prompts during build
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    python3 \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Create user
RUN useradd -m -s /bin/bash openclaw-user

# Set working directory
WORKDIR /home/openclaw-user

# Install Node.js 22.x
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Install OpenClaw globally
RUN npm install -g openclaw@latest

# Create directories
RUN mkdir -p /home/openclaw-user/.openclaw/{skills,data,logs,sessions}

# Copy configuration
COPY --chown=openclaw-user:openclaw-user config/openclaw.json /home/openclaw-user/.openclaw/openclaw.json

# Copy skills
COPY --chown=openclaw-user:openclaw-user skills/ /home/openclaw-user/.openclaw/skills/

# Set permissions
RUN chown -R openclaw-user:openclaw-user /home/openclaw-user/.openclaw

# Switch to non-root user
USER openclaw-user

# Set environment variables
ENV PATH="/home/openclaw-user/.npm-global/bin:$PATH"
ENV NODE_ENV=production

# Expose gateway port
EXPOSE 18789

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:18789/health || exit 1

# Start OpenClaw gateway
CMD ["openclaw", "gateway", "--port", "18789", "--host", "0.0.0.0"]
