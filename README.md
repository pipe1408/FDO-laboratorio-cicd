[![Quality gate status](https://sonarcloud.io/api/project_badges/measure?project=pipe1408_fdo-laboratorio-ci-cd&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=pipe1408_fdo-laboratorio-ci-cd)

# Laboratorio Técnico CI/CD — Fundamentos de DevOps

Implementación de la primera fase de automatización CI/CD para un microservicio REST desarrollado en **Python 3.11** y **FastAPI**, gestionado con **uv**, validado mediante pruebas unitarias y análisis estático en **SonarQube Cloud** desde **GitHub Actions**, y preparado para empaquetado y entrega continua mediante un pipeline declarativo en **Jenkins**.

- **Repositorio:** https://github.com/pipe1408/FDO-laboratorio-cicd
- **Dashboard SonarQube Cloud:** https://sonarcloud.io/dashboard?id=pipe1408_fdo-laboratorio-ci-cd&branch=main
- **Informe Técnico y Evidencias:** [docs/INFORME_TECNICO.md](docs/INFORME_TECNICO.md)

---

## Pipelines Implementados

### 1. Integración Continua (`.github/workflows/ci.yml`)
Se dispara automáticamente ante eventos `push` y `pull_request` hacia `main`:
- **Checkout completo (`fetch-depth: 0`):** Obtiene el historial Git necesario para el análisis diferencial de código nuevo en SonarQube Cloud.
- **Instalación determinística con `uv`:** Configura Python 3.11 e instala las dependencias exactas bloqueadas en `uv.lock` (`uv sync --no-build --frozen`).
- **Pruebas unitarias y cobertura:** Ejecuta `pytest --cov --cov-report=xml` sobre `test_main.py` generando el reporte `coverage.xml`.
- **Análisis estático SAST:** Ejecuta `SonarSource/sonarqube-scan-action` leyendo `sonar-project.properties` para evaluar `main.py`, reportar cobertura y detectar hallazgos de calidad.

### 2. Entrega Continua (`Jenkinsfile`)
Define declarativamente el ciclo de construcción, seguridad y distribución de contenedores:
1. **Checkout:** Descarga la revisión exacta del repositorio (`checkout scm`) y captura el hash corto del commit (`git rev-parse --short HEAD`) como etiqueta de versión (`IMAGE_TAG`).
2. **Build Docker Image:** Construye la imagen `pipe1408/fdo-laboratorio-cicd:<commit-sha>` y `:latest` a partir del `Dockerfile` (`python:3.11-slim` + `uv`).
3. **Security Scan (Trivy):** Inspecciona la imagen generada en busca de vulnerabilidades `HIGH` y `CRITICAL` antes de publicarla.
4. **Push Image to Registry:** Autentica de forma segura con `withCredentials` (`--password-stdin`) y publica ambas etiquetas en DockerHub.
5. **Post / Cleanup:** Cierra sesión (`docker logout`), elimina las imágenes locales del agente y limpia el workspace (`cleanWs()`).

---

## Ejecución Local

### Requisitos previos
- Python 3.11
- [uv](https://docs.astral.sh/uv/)

### Instalación, pruebas y ejecución de la API

```bash
# Instalar dependencias exactas desde uv.lock
uv sync --frozen

# Ejecutar pruebas unitarias con reporte de cobertura
uv run --no-sync pytest --cov --cov-report=xml

# Iniciar el servidor FastAPI
uv run --no-sync uvicorn main:app --host 0.0.0.0 --port 8000
```

Endpoints disponibles en `http://localhost:8000`:
- `GET /health`: Verificación de estado del servicio.
- `GET /docs`: Documentación interactiva OpenAPI.

### Construcción y ejecución con Docker

```bash
docker build -t pipe1408/fdo-laboratorio-cicd:local .
docker run -p 8000:8000 pipe1408/fdo-laboratorio-cicd:local
```