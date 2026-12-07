# Informe de seguridad — Devops Lab U3 (v0.1)

Fecha de la ejecución local: 2026-12-04. Commit: sin control de versiones todavía.

## Resumen

| Herramienta | Alcance | Resultado | Fuente |
|---|---|---|---|
| Bandit 1.9.4 | SAST de `app/` | 0 issues (severidad media o alta) | Ejecutado localmente |
| pip-audit 2.10.1 | Dependencias de `app/requirements.txt` | Sin vulnerabilidades conocidas | Ejecutado localmente |
| SonarQube | Análisis estático completo | Pendiente | Requiere `SONAR_TOKEN` |
| Snyk | Dependencias (CVE) | Pendiente | Requiere `SNYK_TOKEN` |

## Detalle de lo ejecutado

- **Bandit** (`bandit -r app -ll`): sin hallazgos de severidad media o alta sobre 36 sentencias analizadas.
- **pip-audit** (`pip-audit -r app/requirements.txt`): *No known vulnerabilities found* para `flask==3.1.3`, `gunicorn==27.0.1` y `prometheus-client==0.26.0`.

## Hallazgos y recomendaciones (preliminar)

1. **Cobertura de seguridad parcial.** Bandit y pip-audit no reemplazan un análisis completo. Ejecutar SonarQube y Snyk antes de la entrega.
2. **Imagen de contenedor sin escanear.** Falta analizar la imagen con Snyk Container o Trivy. Recomendación: añadirlo al job `build-push` antes del push.
3. **Endpoint de fallo inyectado.** `/api/simulate-error` existe solo con `ENABLE_FAULT_INJECTION=true`. Asegurar que en cualquier entorno distinto al laboratorio esté en `false`.
4. **Tags de imagen no fijados por digest.** `prom/prometheus:v3.13.5`, `grafana/grafana:13.3.1` y `sonarqube:community` usan tag. Recomendación: fijar digest en producción.
5. **Gunicorn con un worker.** Correcto para que los contadores sean consistentes; limita el rendimiento. Documentar como decisión.

## Evidencias pendientes

- [ ] Captura o JSON del análisis de SonarQube (bugs, vulnerabilidades, code smells, cobertura).
- [ ] Captura o salida de Snyk (`snyk test`).
- [ ] Tabla final de vulnerabilidades encontradas, con severidad y acción tomada.
