FROM node:20-alpine

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json* ./ 

RUN npm install

COPY frontend /app

ENV NEXT_TELEMETRY_DISABLED=1 \
    NEXT_PUBLIC_API_BASE=http://backend:8000/api

RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]

