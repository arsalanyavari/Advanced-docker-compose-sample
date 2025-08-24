ARG NODE_VERSION=22.9.0

FROM node:${NODE_VERSION}-bookworm-slim AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --no-audit --omit=dev
COPY . .
RUN npm run build

FROM nginx:1.27-alpine AS develop
RUN apk add --no-cache curl
COPY --from=builder /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx","-g","daemon off;"]

FROM nginx:1.27-alpine AS production
RUN apk add --no-cache curl
COPY --from=builder /app/build /usr/share/nginx/html
RUN printf '%s\n' \
  'server {' \
  '  listen 8080;' \
  '  server_name _;' \
  '  location / {' \
  '    add_header Cache-Control "public, max-age=31536000, immutable";' \
  '    try_files $uri $uri/ /index.html;' \
  '  }' \
  '}' > /etc/nginx/conf.d/default.conf
EXPOSE 8080
ENTRYPOINT ["nginx","-g","daemon off;"]
