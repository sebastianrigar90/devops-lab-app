// CD con Jenkins: valida, planifica y despliega. Producción exige aprobación humana.
pipeline {
  agent { label 'k8s-deployer' } // agente con kubectl; ajustar a tu entorno

  options {
    timestamps()
    timeout(time: 20, unit: 'MINUTES')
    disableConcurrentBuilds()
  }

  parameters {
    string(name: 'IMAGE_TAG', defaultValue: 'latest', description: 'Tag de la imagen (usar el SHA del commit)')
    booleanParam(name: 'DRY_RUN', defaultValue: true, description: 'Solo validar y planear; no aplica cambios')
  }

  environment {
    APP_NS     = 'devops-lab'
    APP_NAME   = 'devops-lab-app'
    IMAGE_REPO = 'ghcr.io/OWNER/devops-lab-app' // reemplazar OWNER
    IMAGE      = "${IMAGE_REPO}:${params.IMAGE_TAG}"
  }

  stages {
    stage('Validar manifiestos') {
      steps {
        withCredentials([file(credentialsId: 'kubeconfig-staging', variable: 'KUBECONFIG')]) {
          sh '''
            kubectl kustomize k8s | sed "s#${IMAGE_REPO}:latest#${IMAGE}#" > rendered.yaml
            kubectl apply --dry-run=server -f rendered.yaml
          '''
        }
      }
    }

    stage('Aprobación humana') {
      when { expression { !params.DRY_RUN } }
      steps {
        input message: "¿Desplegar ${IMAGE} en el namespace ${APP_NS}?", ok: 'Desplegar'
      }
    }

    stage('Desplegar') {
      when { expression { !params.DRY_RUN } }
      steps {
        withCredentials([file(credentialsId: 'kubeconfig-staging', variable: 'KUBECONFIG')]) {
          sh '''
            kubectl apply -f rendered.yaml
            if ! kubectl -n "$APP_NS" rollout status deployment/"$APP_NAME" --timeout=120s; then
              echo "Rollout fallido: revirtiendo a la revisión anterior"
              kubectl -n "$APP_NS" rollout undo deployment/"$APP_NAME"
              exit 1
            fi
          '''
        }
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: 'rendered.yaml', allowEmptyArchive: true
    }
  }
}
