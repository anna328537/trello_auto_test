import yaml
from pathlib import Path

class YamlReader:
    def __init__(self, yaml_path):
        path = Path(yaml_path)
        if not path.exists():
        #如果這個路徑不存在，raise 的意思是主動引發一個錯誤。當程式檢查發現我要讀取的檔案根本不存在時，它會立刻停下來並報錯，而不是繼續往下執行，避免後續因沒有資料而引發難追查的崩潰。
        #FileNotFoundError 是 Python 的一個內建例外錯誤（Exception），它的意思是：「找不到指定的檔案或目錄」。
            raise FileNotFoundError(f'YAML檔不存在:{yaml_path}')
        with open(path,'r',encoding='utf-8') as f:
            # 這邊的f是我定義的 變數名稱 (我叫f是因為開的是檔案)
            self.data = yaml.safe_load(f) or {}
          #  用 yaml 的 safe_load 這個方法 讀 f 這個檔案；or 代表如果沒有把檔案讀好，就回傳一個空字典{}
          #  我用 self.data 來裝 = 右邊的東西

    def get(self, key:str, default=None):
        # default 不知道什麼意思要再查查看
        return self.data.get(key, default if default is not None else [])

    def get_all(self) -> dict:
        return self.data



# yaml_data = YamlReader('test_data/trello/card_case.yaml')
# create_case = yaml_data.get('create_card_cases')
#
# for case in create_case:
#     print(case['name'], case['expected_status'])