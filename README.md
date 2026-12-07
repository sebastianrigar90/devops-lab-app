# DevOps Lab U3 — Pipeline CI/CD con seguridad y monitoreo (v0.1)

Primera versión mínima de la Actividad 1: una app Flask con pipeline de GitHub Actions (CI), Jenkins (CD), análisis de seguridad y monitoreo con Prometheus + Grafana.

## Estructura

```
app/            Flask + métricas Prometheus (/metrics)
tests/          pruebas (cobertura mínima 80%)
Dockerfile      imagen slim, usuario no root (uid 10001)
k8s/            Deployment + Service + Namespace (Kustomize)
Jenkinsfile     CD: validar → planear → aprobar → desplegar → rollback si falla
.github/workflows/ci.yml   CI: lint/tests → seguridad → imagen → disparo a Jenkins
monitoring/     docker-compose, Prometheus (reglas de alerta), Grafana (provisionado)
docs/           informe técnico e informe de seguridad
```

## Ejecución rápida (local, sin contenedores)

```bash
make install   # venv + dependencias fijadas
make lint      # ruff
make test      # pytest + cobertura
make run       # http://localhost:8000
```

## Monitoreo local (Docker)

```bash
export GRAFANA_ADMIN_PASSWORD='cambia-esto'
make up        # app :8000, Prometheus :9090, Grafana :3000
```

- Dashboard: Grafana → carpeta *DevOps Lab* → *Resumen de la app* (provisionado desde `monitoring/grafana/dashboards/`).
- Simular incidente (alertas `HighErrorRate`): la app se levanta con `ENABLE_FAULT_INJECTION=true` solo en compose; `curl localhost:8000/api/simulate-error` en bucle.
- SonarQube opcional: `docker compose -f monitoring/docker-compose.yml --profile security up -d` (requiere `sudo sysctl -w vm.max_map_count=262144`).

## CI/CD

| Paso | Dónde | Requiere |
|---|---|---|
| Ruff, pytest, cobertura | GitHub Actions `test` | nada |
| Bandit, pip-audit | GitHub Actions `security` | nada |
| SonarQube | GitHub Actions `security` | secreto `SONAR_TOKEN`, variable `SONAR_HOST_URL` |
| Snyk | GitHub Actions `security` | secreto `SNYK_TOKEN` |
| Build y push a GHCR | GitHub Actions `build-push` (solo `main`) | nada (usa `GITHUB_TOKEN`) |
| Disparo de CD | GitHub Actions `trigger-cd` | variable `JENKINS_URL`, secretos `JENKINS_USER`, `JENKINS_TOKEN` |
| Validar + planear + aprobar + desplegar | Jenkins (`devops-lab-cd`) | credencial de archivo `kubeconfig-staging`, agente con `kubectl` |

Antes de usar: reemplaza `OWNER` en `k8s/app.yaml` y en `Jenkinsfile` por tu usuario u organización de GitHub (en minúsculas).

Jenkins: crea un job *Pipeline* llamado `devops-lab-cd` con *Pipeline script from SCM* apuntando a este repo. Por seguridad, `DRY_RUN` viene en `true`: el job solo valida y planea. Con `DRY_RUN=false` y la aprobación manual en el paso *Aprobación humana*, se aplica el cambio.

Rollback: si el rollout no queda sano en 120 s, el paso *Desplegar* ejecuta `kubectl rollout undo` y termina en error.

## Lo que aún no está verificado end-to-end

Las pruebas, el lint, el análisis de seguridad local y el arranque de la app sí se ejecutaron. No se ejecutaron aquí: el build de la imagen Docker, el pipeline real en GitHub, Jenkins, el clúster Kubernetes y Grafana con datos reales. Ver `docs/seguridad/informe-seguridad.md` y `docs/informe-tecnico.md` para el estado de cada evidencia.
