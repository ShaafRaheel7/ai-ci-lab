pipeline {
  agent any

  stages {
    stage('Install') {
      steps {
        sh '''
          python3 -m venv .venv
          . .venv/bin/activate
          pip install -r requirements.txt
        '''
      }
    }

    stage('Risk Score') {
      steps {
        sh '''
          . .venv/bin/activate
          git fetch origin main:refs/remotes/origin/main
          python ml/generate_history.py
          python ml/train.py
          python ml/predict_risk.py origin/main
          python ml/flaky.py
        '''
        script {
          env.RISK = readFile('risk_level.txt').trim()
        }
      }
    }

    stage('Lint and Test') {
      parallel {
        stage('Lint') {
          steps {
            sh '. .venv/bin/activate && flake8 app tests --max-line-length 100'
          }
        }
        stage('Test') {
          steps {
            sh '''
              . .venv/bin/activate
              if [ "$RISK" = "LOW" ]; then
                python -m pytest tests -m core
              else
                python -m pytest tests
              fi
            '''
          }
        }
      }
    }

    stage('Performance Gate') {
      when { expression { return env.CHANGE_ID != null } }
      steps {
        sh '''
          . .venv/bin/activate
          git checkout origin/main -- app
          python -m perf.measure perf/baseline.json
          git checkout HEAD -- app
          python -m perf.measure perf/current.json
          python perf/perf_gate.py
        '''
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: 'risk_comment.md,quarantine.txt', allowEmptyArchive: true
    }
    failure {
      sh '''
        echo "=== Risk report ==="
        cat risk_comment.md || true
        echo "=== Quarantine list ==="
        cat quarantine.txt || true
      '''
    }
  }
}
