# Informe Técnico: Implementación de Pipelines CI/CD

- **Asignatura:** Fundamentos de DevOps — Maestría en Arquitectura de Software
- **Autor:** Luis Felipe Ballesteros Gutiérrez
- **Fecha:** 29 de noviembre de 2026
- **Repositorio Público:** https://github.com/pipe1408/FDO-laboratorio-cicd
- **Dashboard SonarQube Cloud:** https://sonarcloud.io/dashboard?id=pipe1408_fdo-laboratorio-ci-cd&branch=main

---

## 1. Contexto y Justificación Arquitectónica

Este documento detalla la implementación funcional de la primera fase de Integración Continua (CI) y Entrega Continua (CD) para un microservicio REST construido en **Python 3.11** y **FastAPI**, preparado para empaquetado reproducible en contenedores Docker y posterior despliegue en Kubernetes.

### Contexto y Evolución Técnica respecto a la Actividad 2
En el diseño arquitectónico planteado en la Actividad 2, el ciclo de integración y entrega de artefactos se estructuró sobre servicios nativos de Azure: **Azure Repos** para control de versiones, **Azure Pipelines** para automatización y **Azure Container Registry (ACR)** para el almacenamiento de imágenes Docker.

Al trasladar dicho diseño a una implementación funcional en esta fase, se decidió reemplazar la suite de Azure por un stack abierto compuesto por **GitHub**, **GitHub Actions**, **Jenkins** y **DockerHub**, conservando los controles fundamentales de calidad y seguridad definidos originalmente (**SonarQube**, **Trivy** y etiquetado inmutable mediante hash de commit). Esta adaptación responde a tres razones prácticas y arquitectónicas:

1. Independencia de proveedor cloud:
2. Optimización de costos en entornos de laboratorio:
3. Familiaridad con las herramientas

---

## 2. Artefactos de Configuración e Implementación

| Archivo | Tecnología | Responsabilidad Técnica |
| :--- | :--- | :--- |
| `main.py` | FastAPI / Python 3.11 | Servicio REST básico (Hello World) con vulnerabilidades intencionales para su detencción en el análisis estático. |
| `test_main.py` | pytest / pytest-cov | Pruebas unitarias y exportación de métricas de cobertura en formato XML (`coverage.xml`). |
| `pyproject.toml` / `uv.lock` | uv | Gestión de dependencias. |
| `.github/workflows/ci.yml` | GitHub Actions | Pipeline CI con checkout, instalación de dependencias, ejecución de pruebas y análisis de código con SonarQube Cloud |
| `sonar-project.properties` | SonarQube Cloud | Propiedades de configuración para el análisis de SonarQube Cloud |
| `Dockerfile` | Docker | Construcción básica de la imagen de la aplicación basada en la documentación oficial de UV |
| `Jenkinsfile` | Jenkins | Pipeline CD con checkout, build Docker, escaneo con Trivy y push a DockerHub. |

---

## 3. Detalle Técnico de los Pipelines

### 3.1. Pipeline de Integración Continua (`.github/workflows/ci.yml`)

El flujo se dispara automáticamente ante eventos `push` sobre `main`:

1. **Checkout con historial completo:** `actions/checkout@v4` con `fetch-depth: 0` para permitir que SonarQube Cloud calcule métricas diferenciales sobre código nuevo.
2. **Sincronización determinística:** Instalación de `uv` y ejecución de `uv sync --no-build --frozen`, garantizando paridad exacta con `uv.lock`.
3. **Pruebas y cobertura:** Corrida de `pytest --cov --cov-report=xml` para validar la lógica de los endpoints y generar `coverage.xml`.
4. **Análisis estático SAST:** Envío del código fuente y el reporte de cobertura a SonarQube Cloud mediante `SonarSource/sonarqube-scan-action` autenticado con el secreto `SONAR_TOKEN`.

Se utilizó como base para esta pipeline, el YAML de ejemplo que se muestra durante la configuración de un nuevo proyecto en [SonarQube Cloud](https://sonarcloud.io/).

### 3.2. Pipeline de Entrega Continua (`Jenkinsfile`)

Define declarativamente el ciclo posterior a la validación del código:

1. **Stage 1 — Checkout:** Descarga la revisión exacta desde Git (`checkout scm`) y extrae el hash corto del commit (`git rev-parse --short HEAD`) guardándolo en `env.IMAGE_TAG`.
2. **Stage 2 — Build Docker Image:** Construye la imagen `pipe1408/fdo-laboratorio-cicd` con doble etiquetado (`:${env.IMAGE_TAG}` y `:latest`).
3. **Stage 3 — Security Scan (Trivy):** Inspecciona la imagen generada en busca de vulnerabilidades de severidad `HIGH` y `CRITICAL` antes de su distribución.
4. **Stage 4 — Push Image to Registry:** Inyecta credenciales de forma segura mediante `withCredentials` y `--password-stdin` para publicar ambas etiquetas en DockerHub.
5. **Post / Cleanup:** Cierra sesión del registro (`docker logout`), elimina las imágenes locales creadas en el agente y limpia el workspace (`cleanWs()`).

---

## 4. Evidencias de Ejecución

### 4.1. Ejecución del Pipeline CI en GitHub Actions
Ejecución exitosa del workflow en GitHub Actions tras realizar `push` a `main`, completando las 6 pruebas unitarias en `test_main.py`, la generación de cobertura y el envío del reporte a SonarQube Cloud:

![Ejecución exitosa del workflow CI en GitHub Actions](img/actions-completed.png)

### 4.2. Análisis Estático y Cobertura en SonarQube Cloud
Dashboard de SonarQube Cloud verificando la indexación de `main.py`, el cálculo de cobertura importado desde `coverage.xml` y la detección efectiva de hallazgos de calidad en el código fuente:

![Dashboard de SonarQube Cloud con cobertura e issues detectados](img/sonar-issues.png)
