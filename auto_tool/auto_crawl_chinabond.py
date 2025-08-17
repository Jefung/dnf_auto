import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def get_yield_at_10years():
    # 1. 配置 ChromeDriver 路径
    # chrome_driver_path = "chromedriver"  # 或完整路径如"C:/path/to/chromedriver.exe"
    #
    # # 2. 创建 Service 对象
    # service = Service(executable_path=chrome_driver_path)

    # 3. 配置浏览器选项
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # 无头模式
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    # 4. 初始化浏览器（新版写法）
    driver = webdriver.Chrome(options=options)

    try:
        # 5. 访问目标页面
        url = "https://yield.chinabond.com.cn/cbweb-mn/yield_main?locale=zh_CN"
        driver.get(url)

        # 6. 等待图表加载
        WebDriverWait(driver, 60).until(
            EC.presence_of_element_located((By.CLASS_NAME, "highcharts-container"))
        )
        time.sleep(2)

        # 7. 提取数据
        js_code = """
        const chart = Highcharts.charts[0];
        if (!chart) return null;
        
        const series = chart.series[0];
        let targetPoint = null;
        
        series.data.forEach(point => {
            if (Math.abs(point.x - 10) < 0.01) {
                targetPoint = point;
            }
        });
        
        return targetPoint ? {
            x: targetPoint.x,
            y: targetPoint.y,
            name: targetPoint.name || '10年期国债收益率'
        } : null;
        """

        result = driver.execute_script(js_code)

        if result:
            print(f"成功获取数据: {result['name']} = {result['y']}%")
            return result['y']
        else:
            print("未找到10年期数据点")
            return None

    except Exception as e:
        print(f"发生错误: {str(e)}")
        return None
    finally:
        driver.quit()


import requests
import json

def send_miaotixing_message(miaotixing_token,content):
    webhook_url = f"https://miaotixing.com/trigger?id={miaotixing_token}"  # 替换真实ID

    proxies = {
        "http": None,
        "https": None
    }

    try:
        response = requests.post(
            webhook_url,
            json={"text": content, "type": "json"},
            proxies=proxies,  # 关键修改：禁用代理
            timeout=10
        )
        return response.status_code == 200
    except Exception as e:
        print(f"请求出错: {str(e)}")
        return False

if __name__ == "__main__":
    miaotixing_token = "tj188O8"
    result = None
    i = 0
    while i < 10:
        result = get_yield_at_10years()
        if result is not None:
            break
        time.sleep(10)
    if result is None:
        send_miaotixing_message(miaotixing_token, "获取10年期收益率失败")
    else:
        send_miaotixing_message(miaotixing_token, f"最终结果 - 10年期收益率: {result}%")

    # print(f"最终结果 - 10年期收益率: {yield_10y}%")
    #



    # message = "测试"
