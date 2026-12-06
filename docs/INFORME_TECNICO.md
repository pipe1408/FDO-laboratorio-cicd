# Informe Técnico: Implementación de Pipeline CI/CD, Seguridad y Observabilidad en Kubernetes

* **Estudiante:** Luis Felipe Ballesteros Gutiérrez
* **Asignatura:** Fundamentos de DevOps - Maestría en Arquitectura de Software
* **Repositorio:** [https://github.com/pipe1408/FDO-laboratorio-cicd](https://github.com/pipe1408/FDO-laboratorio-cicd)

---

## 1. Descripción General y Flujo del Pipeline CI/CD

El proyecto implementa un ciclo de vida completo de **Integración Continua (CI)**, **Entrega/Despliegue Continuo (CD)**, **DevSecOps** y **Observabilidad** sobre una API REST desarrollada en **FastAPI** (`Python 3.11`), empaquetada con Docker y desplegada en un clúster local de Kubernetes (**`kind`**).

La solución adopta una **arquitectura híbrida** desacoplando la validación del código fuente en la nube de la construcción y el despliegue continuo en el entorno de ejecución local:

```text
[Push a main] ──┬──► [GitHub Actions (CI)] ──► Pytest ──► SonarQube Cloud (SAST) ──► Snyk (SCA)
                │
                └──► [Jenkins Local (CD - Poll SCM)] ──► Docker Build ──► Trivy Scan ──► DockerHub Push ──► Kubernetes (kind)
                                                                                                                  │
                                                                                                                  ▼
                                                                                      [Prometheus + Grafana (Observabilidad)]
```

### Etapas del Flujo Implementado

1. **Integración Continua – GitHub Actions (`.github/workflows/ci.yml`):**
   * Se dispara automáticamente ante cada `push` o `pull_request` sobre la rama `main`.
   * Configura el entorno con `uv` para instalar dependencias determinísticas desde `uv.lock`.
   * Ejecuta las pruebas unitarias automatizadas con `pytest` (`test_main.py`).
   * Ejecuta análisis estático de código (**SAST**) mediante **SonarQube Cloud** (`sonar-project.properties`).
   * Ejecuta análisis de composición de software (**SCA**) sobre las dependencias del proyecto con **Snyk**.

2. **Entrega y Despliegue Continuo – Jenkins (`Jenkinsfile`):**
   * **Stage 1 (`Checkout`):** Monitorea cambios en GitHub mediante `pollSCM('* * * * *')` y extrae el hash corto del commit (`git rev-parse --short HEAD`) como etiqueta inmutable de versión.
   * **Stage 2 (`Build Docker Image`):** Construye la imagen del contenedor a partir del `Dockerfile` etiquetándola con el hash del commit y `:latest`.
   * **Stage 3 (`Security Scan - Trivy`):** Audita las capas de la imagen Docker en busca de vulnerabilidades `HIGH` y `CRITICAL`.
   * **Stage 4 (`Push Image to Registry`):** Autentica de forma segura mediante *Jenkins Credentials* y publica la imagen en DockerHub (`pipe1408/fdo-laboratorio-cicd`).
   * **Stage 5 (`Deploy to Kubernetes`):** Aplica los manifiestos declarativos (`k8s/`), actualiza la imagen del contenedor mediante `kubectl set image` en el namespace `laboratorio-cicd-app` y verifica el despliegue sin tiempo de inactividad con `kubectl rollout status`.

3. **Observabilidad – Prometheus y Grafana (`k8s/service-monitor.yaml`):**
   * La aplicación expone métricas nativas en `/metrics` mediante `prometheus-fastapi-instrumentator`.
   * El stack `kube-prometheus-stack` (desplegado en el namespace `laboratorio-cicd-monitoreo`) descubre automáticamente el servicio `fdo-app-service` a través de un recurso `ServiceMonitor` y alimenta un dashboard dedicado en Grafana (`grafana-dashboard.json`).

---

## 2. Herramientas Utilizadas y Justificación Arquitectónica

| Capa | Herramienta | Justificación Técnica y Arquitectónica |
| :--- | :--- | :--- |
| **Control de Versiones y CI** | **GitHub & GitHub Actions** | Integración nativa con el repositorio fuente, ejecución efímera sin costo de infraestructura para pruebas unitarias y conectores oficiales para SonarQube Cloud y Snyk. |
| **Motor de CD** | **Jenkins (Declarative Pipeline)** | Control total sobre el entorno de despliegue local (`kind`), manejo seguro de credenciales hacia DockerHub y portabilidad declarativa mediante `Jenkinsfile`, evitando *vendor lock-in*. |
| **Seguridad (DevSecOps)** | **SonarQube Cloud, Snyk y Trivy** | Cobertura en profundidad (*Defense in Depth*): SonarQube valida calidad y deuda técnica en código; Snyk audita dependencias Python; Trivy inspecciona vulnerabilidades a nivel de sistema operativo e imagen base. |
| **Contenerización y Orquestación** | **Docker & Kubernetes (`kind`)** | Empaquetado reproducible con gestión rápida de dependencias (`uv`) y orquestación declarativa con *liveness/readiness probes* y *rolling updates* en un clúster Kubernetes liviano. |
| **Monitoreo y Visualización** | **Prometheus & Grafana** | Estándar *cloud-native* basado en descubrimiento dinámico (`ServiceMonitor`), evitando configuraciones estáticas por IP y permitiendo visualizar latencia, tasa de peticiones (`RPS`) y consumo de recursos. |

---

## 3. Evidencias de Ejecución (CI/CD y Observabilidad)

### 3.1. Integración Continua (GitHub Actions)
Ejecución exitosa del workflow de CI validando pruebas unitarias, análisis estático en SonarQube Cloud y auditoría de dependencias con Snyk:

![GitHub Actions CI](img2/actions.png)

### 3.2. Entrega Continua y Despliegue en Kubernetes (Jenkins)
Ejecución completa de las 5 etapas del `Jenkinsfile` tras detectar el commit vía `pollSCM`, culminando con el *rolling update* exitoso en `kind`:

![Jenkins Stage View](img2/jenkins.png)

### 3.3. Recolección de Métricas y Visualización (Prometheus y Grafana)
Descubrimiento activo del endpoint `/metrics` de la API FastAPI (`serviceMonitor/laboratorio-cicd-app/fdo-app-monitor/0` en estado **UP**) en Prometheus:

![Prometheus Target UP](img2/prometheus.png)

Dashboard operativo en Grafana (`FDO Laboratorio CI/CD - FastAPI Observability`) visualizando el estado de los pods, memoria residente (RSS), latencia promedio, tasa de peticiones HTTP por segundo (RPS) y uso de CPU durante pruebas de carga y *rolling updates*:

![Grafana Dashboard](img2/grafana.png)

---

## 4. Informe de Seguridad (DevSecOps)

### 4.1. Resultados de Análisis Estático (SonarQube Cloud)
El análisis de calidad y seguridad sobre el código fuente en Python confirmó el cumplimiento del *Quality Gate* sin *bugs* ni vulnerabilidades críticas en la lógica de la aplicación, identificando únicamente observaciones menores de mantenibilidad (*code smells*) documentadas en el tablero:

![SonarQube Cloud Issues](img/sonar-issues.png)

### 4.2. Resultados de Dependencias e Imagen Contenedor (Snyk y Trivy)
El escaneo de dependencias con **Snyk** en GitHub Actions y el análisis de imagen Docker con **Trivy** en Jenkins permitieron auditar tanto las librerías declaradas en `pyproject.toml`/`uv.lock` como los paquetes base del sistema operativo del contenedor:

![Snyk Security Scan](img2/snyk.png)

### 4.3. Vulnerabilidades Identificadas y Recomendaciones de Mejora
1. **Hallazgo en Imagen Base y Paquetes del Sistema (Trivy):** Las imágenes base genéricas de Python suelen incluir binarios del sistema operativo (como `openssl`, `zlib` o utilidades de Debian) con CVEs conocidos de severidad media/alta.
   * *Recomendación:* Utilizar etiquetas específicas y parcheadas (`python:3.12-slim-bookworm`), ejecutar `apt-get update && apt-get upgrade -y` durante el *build* o migrar hacia imágenes *distroless* para reducir la superficie de ataque.
2. **Bloqueo Estricto de Vulnerabilidades Críticas (Quality Gate en CD):** Actualmente Trivy se ejecuta con `--exit-code 0` para permitir visibilidad sin interrumpir el laboratorio.
   * *Recomendación:* En entornos productivos, configurar `--exit-code 1 --severity CRITICAL` para detener automáticamente la publicación de imágenes comprometidas antes de llegar a DockerHub y Kubernetes.
3. **Ejecución del Contenedor como Usuario No Privilegiado:**
   * *Recomendación:* Incorporar un usuario sin privilegios (`USER appuser`) en el `Dockerfile` y definir `securityContext.runAsNonRoot: true` en `k8s/deployment.yaml`.

---

## 5. Reflexión sobre Eficiencia Operativa y Mejora Arquitectónica

La automatización de pruebas unitarias, controles de seguridad y despliegues declarativos reduce drásticamente el tiempo entre la escritura de código y su disponibilidad en Kubernetes (*Lead Time for Changes*), eliminando errores manuales en la construcción de imágenes y actualizaciones de manifiestos. Asimismo, la instrumentación nativa con Prometheus y Grafana permite verificar en tiempo real el comportamiento de cada versión desplegada y observar transiciones sin caída de servicio (*zero-downtime rolling updates*).

### Hallazgo Arquitectónico: Desacoplamiento CI/CD con `pollSCM` en Rama Única
Al analizar el comportamiento operativo de la arquitectura híbrida implementada, se identificó una **condición de carrera (*race condition*) derivada de operar sobre una única rama (`main`)**:

* **Problema:** Cuando se realiza un `push` directo a `main`, **GitHub Actions (CI)** y el mecanismo **`pollSCM` de Jenkins (CD)** detectan el nuevo commit de forma independiente y paralela. Debido a que no existe un bloqueo síncrono entre ambos motores, Jenkins puede construir la imagen Docker, publicarla en DockerHub y desplegarla en Kubernetes incluso si los análisis de seguridad de SonarQube Cloud o Snyk en GitHub Actions aún no han terminado o si reportan fallos.
* **Propuesta de Evolución:**
  1. **Estrategia de Ramificación y *Branch Protection Rules*:** Restringir los *pushes* directos a `main`, exigiendo que todo cambio ingrese mediante *Pull Requests* desde ramas secundarias (`feature/*` o `develop`), configurando los checks de GitHub Actions (`pytest`, SonarQube y Snyk) como requisitos obligatorios antes del *merge*. De este modo, Jenkins (configurado para vigilar únicamente `main`) solo desplegará código previamente certificado.
  2. **Orquestación Basada en Eventos (*Webhook / API Trigger*):** Sustituir el sondeo periódico (`pollSCM`) por una invocación directa desde el paso final exitoso del workflow de GitHub Actions hacia la API de Jenkins, eliminando tanto la latencia de sondeo como el riesgo de desplegar artefactos no validados.
