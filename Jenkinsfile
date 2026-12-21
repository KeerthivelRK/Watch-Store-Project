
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
                sh 'docker compose -p watch-store-project up -d --build'
                sh 'docker compose -p watch-store-project ps'
            }
        }

        stage('Smoke Check') {
            steps {
                sh 'sleep 5'
                sh 'curl -f http://localhost:5000/category/children'
            }
        }
    }
}
