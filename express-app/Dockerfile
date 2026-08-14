FROM node:20-alpine

WORKDIR /usr/src/app

COPY package.json ./
RUN npm install --omit=dev

COPY express.js ./

EXPOSE 4567

CMD ["node", "express.js"]
