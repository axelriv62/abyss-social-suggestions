job "recommendation-system" {
  datacenters = ["dc1"]

  group "app" {
    task "backend" {
      driver = "podman"

      config {
          image = "${IMAGE_NAME}:latest"
        }

      env {
        MONGO_URI = "mongodb://mongo:27017"
        NEO4J_URI = "bolt://neo4j:7687"
      }

      resources {
        cpu    = 500
        memory = 512
      }
    }
  }

  group "mongo" {
    task "mongo" {
      driver = "podman"
        config {
          image = "mongo:6"
          command = "mongod"
          args = ["--replSet", "rs0", "--bind_ip_all"]
        }
    }
  }

  group "neo4j" {
    task "neo4j" {
      driver = "podman"

      config {
        image = "neo4j:5"

        env {
          MONGO_URI = "mongodb://mongo:27017/?replicaSet=rs0"
          MONGO_DB = "databases-recommendations"
          NEO4J_URI = "bolt://neo4j:7687"
          NEO4J_USER = "neo4j"
          NEO4J_PASSWORD = "neo4jadmin"
        }
      }
    }
  }
}