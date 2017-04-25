from ApiClientBase import ApiClientBase

class TaxonomyApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)
        self.__env = env

    def get_resource(self, id):
        return self.get("/taxonomy/v1/resources/{}".format(id)).json()

    def get_resources(self):
        return self.get("/taxonomy/v1/resources").json()

    def get_resource_resourcetypes(self):
        return self.get("/taxonomy/v1/resource-resourcetypes").json()

    def update_resource(self, id, resource):
        return self.put("/taxonomy/v1/resources/{}".format(id), resource)

if __name__ == "__main__":
    cli = TaxonomyApiClient("test")
    cli.get_resources()
