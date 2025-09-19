
FROM node:20-slim as build
WORKDIR /app
COPY package.json /app/
RUN npm install
COPY . /app
RUN npm run build

FROM node:20-slim
WORKDIR /app
COPY --from=build /app/dist /app/dist
RUN npm install -g serve
EXPOSE 3000
CMD ["serve", "-s", "dist", "-l", "3000"]
