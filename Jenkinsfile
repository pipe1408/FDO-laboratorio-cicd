pipeline {
    agent any

    triggers {
        pollSCM('* * * * *')
    }

    environment {
        IMAGE_NAME = 'pipeba1408/fdo-laboratorio-cicd'
    }

    stages {
        stage('1. Checkout') {
            steps {
                checkout scm
                script {
                    env.IMAGE_TAG = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                }
            }
        }

        stage('2. Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${env.IMAGE_TAG} -t ${IMAGE_NAME}:latest ."
            }
        }

        stage('3. Security Scan (Trivy)') {
            steps {
                sh "trivy image --severity HIGH,CRITICAL --exit-code 0 --no-progress ${IMAGE_NAME}:${env.IMAGE_TAG}"
            }
        }

        stage('4. Push Image to Registry') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push ${IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${IMAGE_NAME}:latest
                    '''
                }
            }
        }

        stage('5. Deploy to Kubernetes') {
            steps {
                sh '''
                    kubectl apply -f k8s/
                    kubectl set image deployment/fdo-app fdo-app=${IMAGE_NAME}:${IMAGE_TAG} -n laboratorio-cicd-app
                    kubectl rollout status deployment/fdo-app -n laboratorio-cicd-app --timeout=60s
                '''
            }
        }
    }

    post {
        always {
            sh "docker logout || true"
            sh "docker rmi ${IMAGE_NAME}:${env.IMAGE_TAG} ${IMAGE_NAME}:latest || true"
            cleanWs()
        }
    }
}