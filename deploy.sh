#!/bin/bash

echo "Deploying Site A..."
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml

echo "Deploying Site B..."
kubectl apply -f site-b.yaml
kubectl apply -f service-b.yaml

echo "Checking deployments..."
kubectl rollout status deployment/helpdesk-deployment
kubectl rollout status deployment/helpdesk-site-b

echo "Deployment completed!"
