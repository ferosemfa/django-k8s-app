# TaskFlow — Django K8s CI/CD Practice App

A simple Kanban-style task manager built with Django, designed for practicing
Jenkins CI/CD pipelines and Kubernetes deployments.

## Project Structure

```
django-k8s-app/
├── config/               # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── taskmanager/          # Main app
│   ├── models.py         # Task model
│   ├── views.py          # API + page views
│   ├── urls.py
│   └── templates/
│       └── taskmanager/
│           └── index.html
├── k8s/
│   ├── deployment.yaml   # K8s Deployment (2 replicas)
│   └── service.yaml      # NodePort Service on 30080
├── Dockerfile
├── Jenkinsfile
├── manage.py
└── requirements.txt
```

## Run Locally

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
# Visit http://localhost:8000
```

## Build Docker Image Manually

```bash
docker build -t taskflow-django:latest .
docker run -p 8000:8000 taskflow-django:latest
```

## Jenkins Pipeline Stages

1. **Checkout**       — pulls source from SCM
2. **Lint & Validate** — Python syntax checks
3. **Build**          — builds Docker image tagged with BUILD_NUMBER
4. **Test**           — spins up container, hits /health/ endpoint
5. **Push**           — pushes to registry
6. **Deploy**         — kubectl apply to K8s, waits for rollout

## Setup in Jenkins

1. Create a new **Pipeline** job
2. Set **Pipeline script from SCM** → point to your repo
3. Ensure Jenkins has:
   - `docker` available on the host (mount socket or use DinD)
   - `kubectl` installed and kubeconfig at `/var/jenkins_home/kubeconfig`
   - A local registry running on `localhost:5000`

## Local Registry (if not already running)

```bash
# Start a local Docker registry
docker run -d -p 5000:5000 --name registry registry:2
```

## Deploy to K8s Manually

```bash
# Replace image placeholder and apply
sed "s|IMAGE_PLACEHOLDER|localhost:5000/taskflow-django:latest|g" \
    k8s/deployment.yaml | kubectl apply -f -
kubectl apply -f k8s/service.yaml

# Access via NodePort
# http://localhost:30080
```
