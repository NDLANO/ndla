from .SubCommand import SubCommand
from ..ApiClients import ArticleApiInternClient, DraftApiInternClient
from ..ndla_utils import warning_message, milestone_message, confirm
import json


class UnpublishedField(SubCommand):

    def __init__(self, args):
        super().__init__(args)

        self.env = args.environment
        self.fields_to_compare = self.args.field

        self.article_cli = ArticleApiInternClient(self.env)
        self.draft_cli = DraftApiInternClient(self.env)

    def compare_dumps(self, draft, published):
        for field in self.fields_to_compare:
            draft_field = (draft or {}).get(field)
            published_field = (published or {}).get(field)

            if not draft_field and not published_field:
                continue

            draft_serialized = json.dumps(draft_field, sort_keys=True)
            published_serialized = json.dumps(published_field, sort_keys=True)

            is_different = draft_serialized != published_serialized

            if is_different:
                print(
                    f"Field '{field}' was different for id '{draft.get('id')}' -> '{draft_serialized}' != '{published_serialized}'")
                return False
        else:
            return True

    def start(self):
        filename = self.args.filename
        if not filename:
            warning_message("No filename provided, will not save ids on finish...")
            if not confirm("Continue anyway?"):
                return

        draft_dumps = self.draft_cli.get_sorted_dump(page_size=100)
        published_dumps = self.article_cli.get_sorted_dump(page_size=100)

        published_dumps_dict = {x['id']: x for x in published_dumps}

        ids_with_mismatch = []

        for draft in draft_dumps:
            res = self.compare_dumps(draft, published_dumps_dict.get(draft['id']))
            if not res:
                ids_with_mismatch.append(draft['id'])

        if filename:
            with open(filename, 'w') as jf:
                json.dump(ids_with_mismatch, jf)
                milestone_message(
                    f"Saved ids with unpublished changes for '{','.join(self.fields_to_compare)}' to {filename}!")

    @staticmethod
    def add_args(parser):
        parser.add_argument("environment", help="The target environment")
        parser.add_argument("--field", "-f", help="Fields to compare, can be specified multiple times", action='append')
        parser.add_argument("--filename", "-n", help="Filename to save ids to in a json list")

    @staticmethod
    def help():
        return "Generate a list of articles with unpublished changes in the specified field."
