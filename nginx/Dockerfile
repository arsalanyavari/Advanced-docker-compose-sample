ARG NGINX_VERSION=1.27

FROM nginx:${NGINX_VERSION}-alpine AS builder
WORKDIR /etc/nginx
RUN rm -f conf.d/default.conf || true
COPY default.conf conf.d/default.conf

FROM nginx:${NGINX_VERSION}-alpine AS develop
WORKDIR /etc/nginx
RUN rm -f conf.d/default.conf || true
COPY default.conf conf.d/default.conf
RUN apk add --no-cache curl
EXPOSE 80
STOPSIGNAL SIGQUIT
CMD ["nginx","-g","daemon off;"]

FROM nginx:${NGINX_VERSION}-alpine AS production
WORKDIR /etc/nginx
RUN rm -f conf.d/default.conf || true
COPY default.conf conf.d/default.conf
RUN adduser -D -u 101 nginxuser \
  && mkdir -p /var/cache/nginx /var/run \
  && chown -R 101:101 /var/cache/nginx /var/run
USER 101
EXPOSE 80
RUN apk add --no-cache curl
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD curl -fsS http://localhost/ >/dev/null || exit 1
STOPSIGNAL SIGQUIT
CMD ["nginx","-g","daemon off;"]
