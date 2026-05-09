
## Frontend



## Backend




## db setup:

install one of them to interact with mongodb
- install monogosh
- install mongodbcompass
find them here: https://www.mongodb.com/try/download/compass

mongodb using docker compose:
```
services:
  mongo:
    image: mongo
    restart: always
    ports:
    - 27017:27017 
    environment:
      MONGO_INITDB_ROOT_USERNAME: cap
      MONGO_INITDB_ROOT_PASSWORD: panda
```

install mongodb with docker
> docker run --name mongodb -p 27017:27017 -d mongodb/mongodb-enterprise-server:5.0-ubuntu2004

### Commands:
compass:
- mongodb-compass
- mongodb-compass --verbose

db:
- docker compose -f mongo-compose.yaml up -d
- docker compose -f mongo-compose.yaml down

connection string: `mongodb://cap:pand@localhost:27017/`

