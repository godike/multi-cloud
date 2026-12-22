# DevOps Multicloud Demo: One GitHub repo, two cloud pipelines

A small Python HTTP app with one Dockerfile and one Kubernetes Deployment/Service. AWS uses Jenkins + ECR + EKS. Azure uses Azure Pipelines + ACR + AKS. The two pipelines are **alternatives**, so you can run one or both.

## Local run

```bash
python3 -m unittest discover -s tests -v
python3 app.py
# In another terminal: curl http://localhost:8080/ ; curl http://localhost:8080/healthz
```

## Docker

```bash
docker build -t multicloud-demo:local .
docker run --rm -p 8080:8080 multicloud-demo:local
```

## GitHub

Create an **empty** GitHub repo named `devops-multicloud-demo` (don't auto-create README). Then:

```bash
git init -b main
git add .
git commit -m "Initial multi-cloud DevOps demo"
git remote add origin https://github.com/YOUR_USERNAME/devops-multicloud-demo.git
git push -u origin main
```
Do not commit passwords, keys, kubeconfigs or `.env` files.

## AWS Jenkins setup

1. Create AWS ECR repository `multicloud-demo` and an EKS cluster (`my-eks-cluster` is a placeholder).
2. Set `AWS_REGION` and `EKS_CLUSTER` in `Jenkinsfile`.
3. Use an IAM role or securely managed temporary AWS identity on Jenkins agents, with ECR push + EKS DescribeCluster rights and Kubernetes permissions to deploy in the namespace. Allow EKS nodes to pull ECR images.
4. Jenkins agent needs python3, docker daemon, AWS CLI, and kubectl.
5. Create Jenkins Pipeline from SCM pointing at this GitHub repository and `Jenkinsfile`. Configure GitHub webhook or SCM polling separately as needed.
6. Jenkins builds image, pushes to ECR and replaces the Azure placeholder image when applying Kubernetes manifests.

## Azure DevOps setup

1. Create ACR registry (`myacr` is a placeholder) and AKS cluster (`my-aks-cluster`).
2. Give AKS identity pull rights for the ACR registry.
3. Create an ACR Docker Registry service connection named `acr-service-connection` authorized for image push. Create an Azure Resource Manager service connection named `azure-service-connection`, preferably workload identity federation, authorized to deploy to your AKS cluster.
4. Edit `registryLoginServer`, `azureResourceGroup`, and `kubernetesCluster` in `azure-pipelines.yml`.
5. Create an Azure Pipeline from the GitHub repo and select Existing Azure Pipelines YAML (`azure-pipelines.yml`).
6. The KubernetesManifest task substitutes the container image description with the newly built image.

## Verify deployment (with kubectl connected to the selected cluster)

```bash
kubectl get deployments,pods,svc
kubectl rollout status deployment/multicloud-demo
kubectl port-forward svc/multicloud-demo 8080:80
# In another terminal: curl http://localhost:8080/healthz
```

The Service uses ClusterIP for a safe internal demo; it does not create a public LoadBalancer or ingress. Cloud resource usage may incur costs. Delete resources when no longer needed.

## Interview summary

One GitHub repo -> tests -> container build -> push to registry -> Kubernetes update -> rollout check.
AWS: Jenkins + ECR + EKS. Azure: Azure Pipelines + ACR + AKS.

## Production improvements

Add dependency/image scans, stronger automated tests, branch protection, deployment approvals, external secret storage, pinned image digests, rollout/rollback guidance, and resource quotas.

