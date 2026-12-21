pipeline {
  agent any

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Deploy with Docker Compose') {
      steps {
        sh 'docker compose up -d --build'
        sh 'docker compose ps'
      }
    }

    stage('Smoke Check') {
      steps {
        sh 'curl -sf http://localhost:5000/category/children > /dev/null'
      }
    }
  }
}
