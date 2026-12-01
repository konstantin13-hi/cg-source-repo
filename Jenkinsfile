pipeline {
    agent any

    environment {
        GENERATED_REPO_URL = 'git@github.com:konstantin13-hi/generated-app-repo.git'
        GENERATED_REPO_DIR = 'generated-app-repo'
        HEALTHCHECK_URL = 'http://localhost:8080/actuator/health'
        HEALTHCHECK_ATTEMPTS = '30'
        HEALTHCHECK_INTERVAL_SECONDS = '2'
    }

    stages {
        stage('Setup Python environment') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Validate design artifacts') {
            steps {
                sh '''
                    .venv/bin/python generator/validate_model.py artifacts/model.yaml
                '''
            }
        }

        stage('Clone generated application repository') {
            steps {
                sh '''
                    rm -rf "$GENERATED_REPO_DIR"
                    git clone "$GENERATED_REPO_URL" "$GENERATED_REPO_DIR"
                '''
            }
        }

        stage('Generate application code') {
            steps {
                sh '''
                    .venv/bin/python generator/generate.py artifacts/model.yaml "$GENERATED_REPO_DIR"
                '''
            }
        }

        stage('Verify generated application') {
            steps {
                dir("${GENERATED_REPO_DIR}") {
                    sh '''
                        echo "Generated application files:"
                        ls -la
                        test -f pom.xml
                        test -f Dockerfile
                        test -d src
                    '''
                }
            }
        }

        stage('Build and test generated application') {
            steps {
                dir("${GENERATED_REPO_DIR}") {
                    sh '''
                        mvn clean test
                    '''
                }
            }
        }

        stage('Package generated application') {
            steps {
                dir("${GENERATED_REPO_DIR}") {
                    sh '''
                        mvn package -DskipTests
                        echo "Generated JAR:"
                        ls -lh target/*.jar
                    '''
                }
            }
        }

        stage('Publish generated application') {
            steps {
                dir("${GENERATED_REPO_DIR}") {
                    sh '''
                        git config user.name "Jenkins CG/CD"
                        git config user.email "jenkins@devops-01"

                        git add .

                        if git diff --cached --quiet; then
                            echo "No generated changes to commit."
                        else
                            git commit -m "CG: regenerate application from project artifacts"
                            git push origin main
                        fi
                    '''
                }
            }
        }

        stage('Build Docker image') {
            steps {
                 dir("${GENERATED_REPO_DIR}") {
                     sh '''
                       docker build \
                         --label com.example.project=generated-app \
                         --label com.example.build=${BUILD_NUMBER} \
                         -t generated-app:${BUILD_NUMBER} .
                       docker images generated-app
                     '''
                    }
           }
        }

        stage('Deploy application') {
            steps {
                sh '''
                    echo "Stopping previous application container..."
                    docker rm -f generated-app || true

                    echo "Starting generated-app:${BUILD_NUMBER}..."
                    docker run -d \
                        --name generated-app \
                        --label com.example.project=generated-app \
                        -p 8080:8080 \
                        --restart unless-stopped \
                        generated-app:${BUILD_NUMBER}

                    echo "Application container started."
                    docker ps --filter "name=generated-app"
                '''
             }
        }

        stage('Health check') {
            steps {
                sh '''
                    echo "Checking application health at $HEALTHCHECK_URL..."

                    for i in $(seq 1 "$HEALTHCHECK_ATTEMPTS"); do
                        if curl --fail --silent --show-error --output /dev/null "$HEALTHCHECK_URL"; then
                            echo "Application health check passed."
                            exit 0
                        fi

                        echo "Health check attempt $i/$HEALTHCHECK_ATTEMPTS failed; retrying..."
                        sleep "$HEALTHCHECK_INTERVAL_SECONDS"
                    done

                    echo "Application health check failed."
                    docker logs generated-app
                    exit 1
                '''
            }
        }

        stage('Promote stable version and cleanup') {
            steps {
                sh '''
                    echo "Promoting generated-app:${BUILD_NUMBER} as the current stable version..."
                    docker tag generated-app:${BUILD_NUMBER} generated-app:stable

                    echo "Removing generated-app images older than the 3 latest stable builds..."
                    docker image ls generated-app --format '{{.Tag}}' \
                        | grep -E '^[0-9]+$' \
                        | sort -nr \
                        | tail -n +4 \
                        | while read tag; do
                            docker rmi "generated-app:${tag}" || true
                          done

                    echo "Removing dangling generated-app images and stopped containers..."
                    docker image prune -f --filter label=com.example.project=generated-app
                    docker container prune -f --filter label=com.example.project=generated-app

                    echo "Removing generated workspace artifacts..."
                    rm -rf "$GENERATED_REPO_DIR" .venv
                '''
            }
        }
    }

    post {
        always {
            sh '''
                rm -rf "$GENERATED_REPO_DIR" .venv
                docker image prune -f --filter label=com.example.project=generated-app || true
                docker container prune -f --filter label=com.example.project=generated-app || true
            '''
        }

        success {
            echo 'CG/CI/CD pipeline completed successfully.'
        }

        failure {
            echo 'CG/CI/CD pipeline failed.'
        }
    }
}