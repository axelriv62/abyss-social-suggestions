#!/bin/bash

# Script to initialize the replica set in the MongoDB container
# To run after starting the MongoDB container with the podman-compose

# Access the MongoDB container shell
podman exec -it databases-recommendations-mongodb mongosh

# Initialize the replica set
rs.initiate({
  _id: 'rs0',
  members: [{ _id: 0, host: 'localhost:27017' }]
})
