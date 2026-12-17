FROM node:24-bookworm-slim
RUN npm install -g pnpm@11.25.0 && mkdir -p /app/frontend && chown -R node:node /app
USER node
WORKDIR /app/frontend
COPY --chown=node:node frontend/package.json frontend/pnpm-lock.yaml frontend/pnpm-workspace.yaml ./
RUN --mount=type=cache,id=onenation-pnpm,target=/home/node/.local/share/pnpm/store,uid=1000,gid=1000 \
    pnpm install --frozen-lockfile --prefer-offline --network-concurrency=6 --fetch-timeout=600000
COPY --chown=node:node assets /app/assets
COPY --chown=node:node frontend ./
EXPOSE 5173
CMD ["pnpm", "dev", "--host", "0.0.0.0"]
