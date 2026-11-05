import logging
import time
import os


class Logger:
    def __init__(self, logger_name, log_path, keep_days=14):
        if not os.path.exists(log_path):
            os.makedirs(log_path)
        self._cleanup_old_logs(logger_name, log_path, keep_days)
        self.logname = os.path.join(
            log_path, "{}.log".format(logger_name + "_" + time.strftime("%Y%m%d%H%M"))
        )
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(logging.INFO)

        self.formater = logging.Formatter(
            "[%(asctime)s][%(filename)s]: %(message)s"
        )

        self.filelogger = logging.FileHandler(self.logname, mode="a", encoding="UTF-8")
        self.console = logging.StreamHandler()
        self.console.setLevel(logging.DEBUG)
        self.filelogger.setLevel(logging.DEBUG)
        self.filelogger.setFormatter(self.formater)
        self.console.setFormatter(self.formater)
        self.logger.addHandler(self.filelogger)
        if logger_name in ("SystemLog"):
            self.logger.addHandler(self.console)

    @staticmethod
    def _cleanup_old_logs(logger_name, log_path, keep_days):
        # 每次啟動時刪掉超過 keep_days 天沒更新的 log，避免 Log/ 資料夾越積越多
        # 只刪「這個 logger 產生的檔案」（例如 SystemLog_xxx.log），資料夾裡其他檔案不動
        expire_time = time.time() - keep_days * 24 * 60 * 60
        for file_name in os.listdir(log_path):
            if not (file_name.startswith(logger_name + "_") and file_name.endswith(".log")):
                continue
            file_path = os.path.join(log_path, file_name)
            try:
                if os.path.getmtime(file_path) < expire_time:
                    os.remove(file_path)
            except OSError:
                # 檔案正被其他程式使用（例如另一個測試正在寫）就跳過，下次再刪
                pass


BasePath = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
log_directory = os.path.join(BasePath, "Log")
logger = Logger(logger_name="SystemLog", log_path=log_directory).logger