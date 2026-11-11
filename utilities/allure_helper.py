import allure


# ===== allure 記錄用：截圖並附加到報告 =====
# get_driver.screenshot 只會把圖存到 screen_shot 資料夾；再用 allure.attach.file 把同一張圖附加到當下的 allure 步驟裡，
# 報告上點開步驟就能直接看到畫面，不用另外去資料夾找
# 放在 utilities 讓所有測試檔共用（board、list、card、global_features、test_flow）
def attach_screenshot(get_driver, path, name):
    get_driver.screenshot(path=path)
    allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
