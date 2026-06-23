pipeline {
    agent any

    environment {
        IMAGE_NAME    = 'cicd-app'
        IMAGE_TAG     = "${BUILD_NUMBER}"
        REGISTRY      = "${ECR_REGISTRY}"
        STACK_NAME    = 'appstack'
        SWARM_MANAGER = "${SWARM_MANAGER_IP}"
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    pip install pytest pytest-cov -q
                    pytest app/ --cov=app --cov-report=xml -v || true
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'test-results/*.xml'
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh 'sonar-scanner -Dsonar.projectKey=cicd-pipeline'
                }
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                sh """
                    docker build -t ${IMAGE_NAME}:${IMAGE_TAG} ./app
                    docker tag ${IMAGE_NAME}:${IMAGE_TAG} ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}
                    docker tag ${IMAGE_NAME}:${IMAGE_TAG} ${REGISTRY}/${IMAGE_NAME}:latest
                """
            }
        }

        stage('Security Scan') {
            steps {
                sh "trivy image --exit-code 0 --severity HIGH,CRITICAL ${IMAGE_NAME}:${IMAGE_TAG}"
            }
        }

        stage('Push to Registry') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'ecr-creds',
                    usernameVariable: 'AWS_ACCESS_KEY_ID',
                    passwordVariable: 'AWS_SECRET_ACCESS_KEY')]) {
                    sh """
                        aws ecr get-login-password --region ap-south-1 | \
                        docker login --username AWS --password-stdin ${REGISTRY}
                        docker push ${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${REGISTRY}/${IMAGE_NAME}:latest
                    """
                }
            }
        }

        stage('Deploy to Swarm') {
            steps {
                sshagent(['swarm-manager-key']) {
                    sh """
                        ssh -o StrictHostKeyChecking=no ubuntu@${SWARM_MANAGER} \
                        "IMAGE_TAG=${IMAGE_TAG} ECR_REGISTRY=${REGISTRY} \
                        docker stack deploy -c /opt/stacks/docker-stack.yml ${STACK_NAME} --with-registry-auth"
                    """
                }
            }
        }

        stage('Health Check') {
            steps {
                sh "sleep 20"
                sh "bash scripts/health-check.sh http://${SWARM_MANAGER}:5000"
            }
        }
    }

    post {
        success {
            echo "Deployment ${BUILD_NUMBER} succeeded — Deployment Frequency +1"
        }
        failure {
            echo "Build failed — triggering rollback"
            sshagent(['swarm-manager-key']) {
                sh "ssh ubuntu@${SWARM_MANAGER} 'docker service rollback ${STACK_NAME}_app || true'"
            }
        }
        always {
            sh "docker rmi ${IMAGE_NAME}:${IMAGE_TAG} || true"
            cleanWs()
        }
    }
}
