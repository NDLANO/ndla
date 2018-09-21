import requests

class SlackClient:
    def __init__(self, token, channel):
        self.token = token
        self.channel = channel

    def send_file(self, filename, title, content):
        data = {
            "token": self.token,
            "channels": self.channel,
            "filename": filename,
            "filetype": "txt",
            "title": title,
            "content": content,
        }
        resp = requests.post("https://slack.com/api/files.upload", data=data)
        if resp.status_code != 200:
            raise Exception("Failed to publish results to slack: response ({}) body was '{}'".format(resp.status_code, resp.text))
        return resp.json()
