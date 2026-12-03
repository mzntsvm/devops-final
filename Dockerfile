FROM node:20-alpine

WORKDIR /app

# 1. Сначала манифесты зависимостей — этот слой кэшируется,
#    пока package*.json не меняются
COPY package*.json ./
RUN npm ci --omit=dev && npm cache clean --force

# 2. Потом исходный код — меняется часто, поэтому в самом конце
COPY src ./src

ENV NODE_ENV=production
EXPOSE 3000

USER node
CMD ["node", "src/server.js"]
