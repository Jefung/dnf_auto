import requests
import json

import requests
import json

def send_miaotixing_message(content):
    webhook_url = "https://miaotixing.com/trigger?id=xxxxxx"  # 替换真实ID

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

# 使用示例
if __name__ == "__main__":
    message = "国债收益率监控：10年期收益率已更新为2.85%"
    send_miaotixing_message(message)