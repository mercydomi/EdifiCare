FROM node:22.16.0-alpine AS compilacion
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
ENV VITE_AUTH_API_URL=/auth VITE_FINANCE_API_URL=/finance VITE_COMMUNITY_API_URL=/community
RUN npm run build

FROM nginx:1.27.5-alpine AS ejecucion
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=compilacion /app/dist /usr/share/nginx/html
USER nginx
EXPOSE 8080
ENTRYPOINT ["nginx", "-g", "daemon off;"]
