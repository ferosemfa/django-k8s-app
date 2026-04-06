pipeline {
    agent any

    environment {
        IMAGE_NAME     = "taskflow-django"
        IMAGE_TAG      = "${BUILD_NUMBER}"
        // Change this to your registry, e.g. docker.io/yourusername
        REGISTRY       = "localhost:5000"
        FULL_IMAGE     = "${REGISTRY}/${IMAGE_NAME}:${IMAGE_TAG}"
        LATEST_IMAGE   = "${REGISTRY}/${IMAGE_NAME}:latest"
        KUBECONFIG     = "/var/jenkins_home/kubeconfig"
    }

    stages {

        stage('Checkout') {
            steps {
                echo "==> Checking out source code"
                checkout scm
            }
        }

        stage('Lint & Validate') {
            steps {
                echo "==> Running basic checks"
                sh '''
                    python3 -m py_compile manage.py
                    python3 -m py_compile config/settings.py
                    python3 -m py_compile taskmanager/models.py
                    python3 -m py_compile taskmanager/views.py
                    echo "Syntax check passed"
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                echo "==> Building Docker image: ${FULL_IMAGE}"
                sh '''
                    docker build -t ${FULL_IMAGE} -t ${LATEST_IMAGE} .
                    echo "Build complete"
                    docker images | grep ${IMAGE_NAME}
                '''
            }
        }

        stage('Test Image') {
            steps {
                echo "==> Running smoke test against container"
                sh '''
                    # Start container in background
                    docker run -d --name taskflow-test \
                        -p 8099:8000 \
                        -e DEBUG=True \
                        ${FULL_IMAGE}

                    # Wait for startup
                    sleep 5

                    # Health check
                    curl -f http://localhost:8099/health/ || (docker logs taskflow-test && exit 1)
                    echo "Health check passed"

                    # Cleanup
                    docker stop taskflow-test
                    docker rm taskflow-test
                '''
            }
            post {
                failure {
                    sh 'docker stop taskflow-test || true && docker rm taskflow-test || true'
                }
            }
        }

        stage('Push to Registry') {
            steps {
                echo "==> Pushing image to registry"
                sh '''
                    docker push ${FULL_IMAGE}
                    docker push ${LATEST_IMAGE}
                    echo "Push complete"
                '''
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                echo "==> Deploying to Kubernetes"
                sh '''
                    # Update image tag in deployment manifest
                    sed "s|IMAGE_PLACEHOLDER|${FULL_IMAGE}|g" k8s/deployment.yaml | \
                        kubectl --kubeconfig=${KUBECONFIG} apply -f -

                    kubectl --kubeconfig=${KUBECONFIG} apply -f k8s/service.yaml

                    # Wait for rollout
                    kubectl --kubeconfig=${KUBECONFIG} rollout status \
                        deployment/taskflow-django \
                        --timeout=120s

                    echo "Deployment complete"
                    kubectl --kubeconfig=${KUBECONFIG} get pods -l app=taskflow-django
                '''
            }
        }

    }

    post {
        success {
            echo "Pipeline SUCCESS — Build #${BUILD_NUMBER} deployed"
        }
        failure {
            echo "Pipeline FAILED — Check logs above"
        }
        always {
            // Clean up dangling images to save disk space
            sh 'docker image prune -f || true'
        }
    }
}
