job "recommendation-system" {
  datacenters = ["iutlens"]

  group "backend" {
    task "backend" {
      driver = "podman"
      config {
        image = "${IMAGE_NAME}:latest"
      }
      env {
        MONGO_URI = "mongodb://mongo:27017"
        NEO4J_URI = "bolt://neo4j:7687"
        NEO4J_USER = "neo4j"
        NEO4J_PASSWORD = "neo4jadmin"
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
      resources {
        cpu    = 500
        memory = 2048
      }
    }
  }

  group "neo4j" {
    task "neo4j" {
      driver = "podman"
      config {
        image = "neo4j:5"
      }
      env {
        NEO4J_USER = "neo4j"
        NEO4J_PASSWORD = "neo4jadmin"
      }
      resources {
        cpu    = 500
        memory = 2048
      }
    }
  }
}
