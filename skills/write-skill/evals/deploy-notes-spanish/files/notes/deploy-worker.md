# Deploy the worker

```
docker build -t registry.example.com/worker:$(git rev-parse --short HEAD) .
docker push registry.example.com/worker:$(git rev-parse --short HEAD)
kubectl set image deploy/worker worker=registry.example.com/worker:$(git rev-parse --short HEAD)
kubectl rollout status deploy/worker --timeout=120s
```
