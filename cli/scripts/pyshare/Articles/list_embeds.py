from .QuerysearchSubCommand import QuerysearchSubCommand

data_resource_types = ["external", "iframe", "nrk"]


class ListEmbeds(QuerysearchSubCommand):
    def start(self) -> None:
        query_string_parts = []
        for type in data_resource_types:
            query_string_parts.append(f"ndlaembed[data-resource='{type}']")

        self._get_embed_list(",".join(query_string_parts))

    @staticmethod
    def help() -> str:
        return f"Generate list of embeds in environment (specifically data-resources of types: {','.join(data_resource_types)})."
