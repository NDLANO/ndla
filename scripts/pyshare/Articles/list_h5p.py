from .QuerysearchSubCommand import QuerysearchSubCommand


class ListH5P(QuerysearchSubCommand):
    def start(self) -> None:
        self._get_embed_list("ndlaembed[data-resource='h5p']", "data-path")

    @staticmethod
    def help() -> str:
        return "Generate list of h5p embeds in environment."
