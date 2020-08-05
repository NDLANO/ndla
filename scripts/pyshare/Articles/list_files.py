from .LegacyArticlesBase import LegacyArticlesBase


class ListFiles(LegacyArticlesBase):
    def start(self):
        self._get_embed_list("embed[data-resource='file']", "data-path")

    @staticmethod
    def help():
        return "Generate list of file embeds in environment"
