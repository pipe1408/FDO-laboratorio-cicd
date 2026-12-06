[![Quality gate status](https://sonarcloud.io/api/project_badges/measure?project=pipe1408_fdo-laboratorio-ci-cd&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=pipe1408_fdo-laboratorio-ci-cd)

# Laboratorio Técnico CI/CD — Fundamentos de DevOps

# FDO - Laboratorio CI/CD, Seguridad y Observabilidad en Kubernetes

Implementación de un pipeline completo de **Integración Continua (CI)**, **Entrega/Despliegue Continuo (CD)**, **DevSecOps** y **Observabilidad** para una API REST desarrollada en **FastAPI**, desplegada en **Kubernetes (`kind`)**.

* **Informe Técnico Completo:** [docs/INFORME_TECNICO.md](docs/INFORME_TECNICO.md)

---

## Arquitectura del Proyecto

* **Aplicación:** API REST en Python 3.11 con FastAPI, pruebas unitarias con `pytest` y métricas Prometheus en `/metrics` (`prometheus-fastapi-instrumentator`).
* **Integración Continua (CI):** GitHub Actions (`.github/workflows/ci.yml`) ejecutando `pytest`, **SonarQube Cloud** (SAST) y **Snyk** (SCA).
* **Entrega Continua (CD):** Jenkins Declarative Pipeline (`Jenkinsfile`) con `pollSCM`, construcción de imagen Docker, escaneo de vulnerabilidades con **Trivy**, publicación en **DockerHub** (`pipe1408/fdo-laboratorio-cicd`) y despliegue automatizado en **Kubernetes (`kind`)**.
* **Observabilidad:** **Prometheus** y **Grafana** (`kube-prometheus-stack`) recolectando métricas mediante `ServiceMonitor` y visualizadas en el dashboard [`grafana-dashboard.json`](grafana-dashboard.json).

---

## Estructura del Repositorio

```text
├── .github/workflows/ci.yml   # Pipeline CI en GitHub Actions (Pytest, SonarQube, Snyk)
├── docs/
│   ├── INFORME_TECNICO.md     # Informe técnico, evidencias y análisis de seguridad
│   ├── img/                   # Evidencias de análisis estático y CI
│   └── img2/                  # Evidencias de CI/CD, seguridad y observabilidad
├── k8s/
│   ├── _namespace.yaml        # Namespace laboratorio-cicd-app
│   ├── deployment.yaml        # Deployment FastAPI con probes de salud
│   ├── service.yaml           # Service ClusterIP expuesto en puerto 80 -> 8000
│   └── service-monitor.yaml   # ServiceMonitor para descubrimiento en Prometheus
├── Dockerfile                 # Imagen de producción basada en Python 3.11 + uv
├── Jenkinsfile                # Pipeline CD declarativo (Build, Trivy, Push, K8s Deploy)
├── grafana-dashboard.json     # Modelo JSON del dashboard operativo en Grafana
├── main.py                    # Código fuente de la API FastAPI
├── test_main.py               # Pruebas unitarias con pytest
├── pyproject.toml             # Definición del proyecto y dependencias
└── sonar-project.properties   # Configuración de SonarQube Cloud
```

---

## Ejecución Local y Pruebas

1. **Instalar dependencias y ejecutar pruebas unitarias:**
   ```bash
   uv sync
   uv run pytest
   ```

2. **Levantar la API localmente:**
   ```bash
   uv run uvicorn main:app --reload --port 8000
   ```
   Documentación interactiva disponible en `http://localhost:8000/docs` y métricas en `http://localhost:8000/metrics`.

---

## Despliegue y Monitoreo en Kubernetes (`kind`)

1. **Aplicar manifiestos de la aplicación y monitoreo:**
   ```bash
   kubectl apply -f k8s/
   kubectl get all -n laboratorio-cicd-app
   ```

2. **Acceder a la API desplegada en el clúster:**
   ```bash
   kubectl port-forward svc/fdo-app-service -n laboratorio-cicd-app 8000:80
   ```

3. **Acceder a Prometheus y Grafana (`laboratorio-cicd-monitoreo`):**
   ```bash
   # Prometheus (http://localhost:9090/targets)
   kubectl port-forward svc/monitoreo-kube-prometheus-prometheus -n laboratorio-cicd-monitoreo 9090:9090

   # Grafana (http://localhost:3000 - importar grafana-dashboard.json)
   kubectl port-forward svc/monitoreo-grafana -n laboratorio-cicd-monitoreo 3000:80
   ```