from .QuerysearchSubCommand import QuerysearchSubCommand


class ListFiles(QuerysearchSubCommand):
    def start(self):
        self._get_embed_list("ndlaembed[data-resource='file']", "data-path")

    @staticmethod
    def help():
        return "Generate list of file embeds in environment."
