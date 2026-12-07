# Informe técnico — Actividad 1: Pipeline CI/CD con seguridad y monitoreo

## 1. Flujo CI/CD

```
push / PR ──► CI (GitHub Actions)
              ├─ test: ruff → pytest (cobertura ≥ 80%)
              ├─ security: bandit → pip-audit → SonarQube → Snyk
              └─ build-push (solo main): imagen → ghcr.io/<owner>/devops-lab-app:<sha>
                    └─ trigger-cd: POST a Jenkins con IMAGE_TAG=<sha>, DRY_RUN=false
                                      │
CD (Jenkins) ◄────────────────────────┘
              ├─ Validar: kustomize + kubectl apply --dry-run=server
              ├─ Aprobación humana (input)           ← punto de control
              ├─ Desplegar: apply + rollout status (120 s)
              └─ Fallo → rollout undo (rollback a la revisión anterior)

Kubernetes (namespace devops-lab): Deployment 2 réplicas, probes /healthz,
RollingUpdate maxUnavailable=0, usuario 10001, filesystem de solo lectura.

Monitoreo: app expone /metrics → Prometheus (scrape 15 s, reglas de alerta)
           → Grafana (dashboard provisionado).
```

## 2. Herramientas y justificación

| Herramienta | Rol | Por qué esta y no otra |
|---|---|---|
| GitHub Actions | CI: calidad, seguridad, build de imagen | Integrada con el repo y GHCR; sin servidor propio. |
| Jenkins | CD con aprobación manual | Requisito del curso; permite el gate de aprobación y credenciales separadas del código. |
| Ruff + pytest | Lint y pruebas | Rápidos, un solo binario/paquete. |
| Bandit | SAST para Python | Gratuito, sin cuenta; cubre el paso de seguridad aunque no haya token. |
| pip-audit | Vulnerabilidades en dependencias | Gratuito, usa la base de PyPI; falla el pipeline si encuentra CVE conocidas. |
| SonarQube | Análisis estático completo | Requisito del curso; se activa con `SONAR_TOKEN`. |
| Snyk | Vulnerabilidades de dependencias (y contenedor en el futuro) | Requisito del curso; se activa con `SNYK_TOKEN`. |
| Prometheus v3.13 LTS | Métricas y alertas | Línea LTS con soporte hasta jul-2027: menos actualizaciones. |
| Grafana 13.3 | Dashboards provisionados como código | Versión vigente; el dashboard vive en el repo. |
| Kustomize (en kubectl) | Manifiestos sin dependencias extra | Viene con kubectl; sin Helm para esta versión mínima. |

Versiones a revalidar antes de la entrega: `actions/checkout` (v6 confirmado; hay menciones de v7 en mirrors), `actions/setup-python@v6`, `actions/upload-artifact@v4`, `sonarsource/sonar-scanner-cli` (sin tag fijado) y la imagen de SonarQube `sonarqube:community`.

## 3. Evidencia de seguridad y monitoreo

| Evidencia | Estado |
|---|---|
| Resultado de Bandit y pip-audit (local) | Obtenido — ver `docs/seguridad/informe-seguridad.md` |
| Resultado de SonarQube | Pendiente: ejecutar el pipeline con `SONAR_TOKEN` |
| Resultado de Snyk | Pendiente: ejecutar con `SNYK_TOKEN` |
| Capturas del pipeline de GitHub Actions (CI) | Pendiente |
| Capturas de Jenkins (CD, plan y aprobación) | Pendiente |
| Captura del dashboard de Grafana con datos | Pendiente |
| Captura de una alerta disparada (`HighErrorRate`) | Pendiente |

## 4. Medidas de seguridad aplicadas

- Secretos solo en GitHub Secrets y en credenciales de Jenkins; ningún secreto en el código.
- Contenedor sin root, filesystem de solo lectura, sin capacidades Linux, `no-new-privileges`.
- Imagen base `python:3.13-slim` (multi-stage: el build no queda en la imagen final).
- Errores 5xx de prueba solo con `ENABLE_FAULT_INJECTION=true`.
- Despliegue a Kubernetes con aprobación humana y `DRY_RUN` por defecto.

## 5. Reflexión sobre eficiencia operativa

- Qué se automatizó: lint, pruebas, escaneo, build, disparo de CD y rollback.
- Qué sigue siendo manual y por qué: la aprobación de despliegue (decisión de riesgo).
- Qué cambiaría en la siguiente versión: escaneo de la imagen con Trivy o Snyk Container, imagen distroless, Alertmanager para notificaciones, GitOps con Argo CD en lugar de `kubectl apply` desde Jenkins.

<!-- Completar con la reflexión propia del equipo sobre impacto y mejoras. -->
