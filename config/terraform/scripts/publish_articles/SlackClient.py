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
        print("Sending file: {} ({}) to slack ({})...".format(title, filename, self.channel))
        resp = requests.post("https://slack.com/api/files.upload", data=data)
        if resp.status_code != 200:
            msg = "Failed to publish results to slack: response ({}) body was '{}'".format(resp.status_code, resp.text)
            print(msg)
            raise Exception(msg)
        return resp.json()
