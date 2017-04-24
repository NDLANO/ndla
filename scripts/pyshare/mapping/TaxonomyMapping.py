from json import dumps
from ..ApiClients import TaxonomyApiClient

class TaxonomyMapping:
    def __init__(self):
        self.__cli = TaxonomyApiClient("local")

    def start(self, settings):
        for res in self.__cli.get_resources():
            print dumps(res, indent=2)
            #print "update", res["id"], res["name"]
