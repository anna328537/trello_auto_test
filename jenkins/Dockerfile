# Jenkins 的安裝清單：官方 Jenkins + Python（跑測試用）+ Allure（產生報告用）
FROM jenkins/jenkins:lts-jdk21

# 安裝軟體需要管理員權限
USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv \
    && rm -rf /var/lib/apt/lists/*

# 安裝 Allure，版本跟 GitHub Actions 用的一樣
# 故意不加進 PATH：讓測試的 conftest.py 找不到它，才不會在遮蔽金鑰之前就先產生報告
ARG ALLURE_VERSION=2.46.2
ARG ALLURE_SHA256=43da085ce226c239c886d2818e4eec7be2a9a09ac0f3f42a6b092cdb27be696e
RUN curl -fsSL -o /tmp/allure.zip "https://repo1.maven.org/maven2/io/qameta/allure/allure-commandline/${ALLURE_VERSION}/allure-commandline-${ALLURE_VERSION}.zip" \
    && echo "${ALLURE_SHA256}  /tmp/allure.zip" | sha256sum -c - \
    && unzip -q /tmp/allure.zip -d /opt \
    && mv "/opt/allure-${ALLURE_VERSION}" /opt/allure \
    && rm /tmp/allure.zip

# 裝完換回一般使用者，Jenkins 不用管理員權限執行
USER jenkins
