from ApiClientBase import ApiClientBase

class TaxonomyApiClient(ApiClientBase):
    def __init__(self, env):
        ApiClientBase.__init__(self, env)
        self.__env = env

    def get_resources(self):
        return self.get("/taxonomy/v1/resources").json()

    def update_resource(self, id, res):
        return self.put("/taxonomy/v1/resources/{}".format(id), res)

if __name__ == "__main__":
    cli = TaxonomyApiClient("test")
    cli.get_resources()
