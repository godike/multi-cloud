pipeline {
    agent any
    environment {
        AWS_REGION = 'ap-south-1'
        ECR_REPO = 'multicloud-demo'
        EKS_CLUSTER = 'my-eks-cluster'
    }
    stages {
        stage('Checkout') { steps { checkout scm } }
        stage('Test') {
            steps { sh 'python3 -m unittest discover -s tests -v' }
        }
        stage('Build and Push to ECR') {
            steps {
                sh '''
                    set -eu
                    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
                    REGISTRY="$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"
                    IMAGE="$REGISTRY/$ECR_REPO:$BUILD_NUMBER"
                    aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "$REGISTRY"
                    docker build -t "$IMAGE" .
                    docker push "$IMAGE"
                '''
            }
        }
        stage('Deploy to EKS') {
            steps {
                sh '''
                    set -eu
                    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
                    IMAGE="$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO:$BUILD_NUMBER"
                    export KUBECONFIG="$WORKSPACE/.kubeconfig"
                    aws eks update-kubeconfig --region "$AWS_REGION" --name "$EKS_CLUSTER" --kubeconfig "$KUBECONFIG"
                    sed "s|myacr.azurecr.io/multicloud-demo:initial|$IMAGE|g" k8s/deployment.yaml | kubectl apply -f -
                    kubectl rollout status deployment/multicloud-demo --timeout=180s
                '''
            }
        }
    }
    post {
        always { sh 'rm -f .kubeconfig' }
    }
}
