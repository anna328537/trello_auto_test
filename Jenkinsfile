// Jenkins 的執行步驟：跑 Trello API 測試，並產生 Allure 報告
// 跟 .github/workflows/api-tests.yml 做的事情一樣，只是改由自己電腦上的 Jenkins 執行
pipeline {
    agent any

    options {
        disableConcurrentBuilds()                  // 一次只跑一個，避免互相刪到 Trello 資料
        timeout(time: 10, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))  // 只保留最近 20 次紀錄
    }

    environment {
        PYTHONUTF8 = '1'                           // 讓中文正常顯示
    }

    stages {
        stage('清掉上次的結果') {
            steps {
                sh 'rm -rf allure-results allure-report test-results config/token.json'
            }
        }

        stage('安裝套件') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -q -r requirements.txt
                '''
            }
        }

        stage('執行 API 測試') {
            steps {
                // 從 Jenkins 的 Credentials（加密保存區）拿出 key 和 token
                withCredentials([
                    string(credentialsId: 'TRELLO_API_KEY', variable: 'TRELLO_API_KEY'),
                    string(credentialsId: 'TRELLO_TOKEN', variable: 'TRELLO_TOKEN')
                ]) {
                    sh '''
                        python3 -c "
import json, os
secrets = {'trello': {'api_key': os.environ['TRELLO_API_KEY'].strip(), 'token': os.environ['TRELLO_TOKEN'].strip()}}
json.dump(secrets, open('config/token.json', 'w'))
"
                        .venv/bin/pytest testcase/api_test --junitxml=test-results/junit.xml
                    '''
                }
            }
        }
    }

    post {
        // 測試成功或失敗都會做：先遮蔽金鑰，再產生報告
        // 任何一步失敗就會停下來，所以遮蔽沒成功時不會有報告
        always {
            sh 'rm -f config/token.json'
            script {
                // 測試沒有跑到（例如套件安裝失敗）就沒有結果，不用產生報告
                if (fileExists('allure-results')) {
                    withCredentials([
                        string(credentialsId: 'TRELLO_API_KEY', variable: 'TRELLO_API_KEY'),
                        string(credentialsId: 'TRELLO_TOKEN', variable: 'TRELLO_TOKEN')
                    ]) {
                        sh '''
                            python3 .github/scripts/mask_report.py allure-results
                            python3 .github/scripts/mask_report.py test-results
                        '''
                    }
                    junit 'test-results/junit.xml'         // 在 Jenkins 頁面顯示通過、失敗的測試
                    // 產生 Allure 報告，直接在 Jenkins 頁面打開（要先裝 Allure 外掛）
                    // 'allure' 是 Manage Jenkins → Tools 裡設定的名稱，要一模一樣
                    allure commandline: 'allure', includeProperties: false, results: [[path: 'allure-results']]
                }
            }
        }
    }
}
