FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# Copy the built site into the shared volume and exit.
CMD ["cp", "-r", "/app/build/.", "/static/"]
