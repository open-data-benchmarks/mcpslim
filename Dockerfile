FROM node:22-alpine
WORKDIR /app
COPY package.json ./
COPY bin ./bin
COPY src ./src
COPY SKILL.md SECURITY.md gemini-extension.json ./
RUN chown -R node:node /app
USER node
ENTRYPOINT ["node", "/app/bin/cli.js", "mcp"]
