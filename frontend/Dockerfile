# Multi-stage frontend image (Practical 11): build React, serve with nginx.
FROM node:24-alpine AS build
WORKDIR /fe
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
ARG VITE_API_URL=
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

FROM nginx:1.27-alpine
ENV API_UPSTREAM=backend:8766
COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /fe/dist /usr/share/nginx/html
EXPOSE 80
