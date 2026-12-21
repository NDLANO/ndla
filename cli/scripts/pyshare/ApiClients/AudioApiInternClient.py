from .ApiClientBase import InternApiClientBase


class AudioApiInternClient(InternApiClientBase):
    default_content_type = "audio"

    def __init__(self, env: str):
        super().__init__(env, "audio-api", dest_port=80, local_port=30014)
