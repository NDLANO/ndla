class ListingImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__file = settings["file"]

    def start(self, settings):
        if not settings["file"]:
            fail_with_message("The --file parameter needs to be set!")

        if settings['env'] == "local":
            _import_covers('local', 'localhost', 30016, settings["file"])
        else:
            with NDLASSHTunnel(settings['env'], 'listing-api', 'localhost', 80) as tunnel:
                _import_covers(tunnel.local_bind_address, tunnel.local_bind_port, settings["file"])

    def __csv_cover_to_api_cover(env, cover):
        if not cover["articleApiId"]:
            if env != "local":
                with NDLASSHTunnel(env, 'article-api', 'localhost', 80) as tunnel:
                    import_status = _import_node(cover["NDLA node id"], tunnel.local_bind_address, tunnel.local_bind_port)
            else:
                import_status = _import_node(cover["NDLA node id"], "localhost", 30002)

            new_id = _get_article_id_from_import_status(cover["NDLA node id"], import_status)
            cover["articleApiId"] = new_id

        def transform_csv_labels(types, labels_list):
            result = []
            for typ, labels in zip(types, labels_list):
                result += [{
                    "type": typ,
                    "labels": map(lambda x: x.strip(), labels.split(","))
                }]
            return result

        return {
            "language": "nb", # TODO
            "description": cover["description"],
            "title": cover["title"],
            "coverPhotoUrl": cover["coverPhotoUrl"],
            "articleApiId": int(cover["articleApiId"]),
            "labels": transform_csv_labels(cover["type"], cover["labels"])
        }

    def _import_cover(env, host, port, cover):
        url = "http://{}:{}/intern/newcover".format(host, port)
        cover = __csv_cover_to_api_cover(env, cover)
        response = requests.post(url, json=cover)

        if response.status_code != 200:
            print "Failed to import! status code=", response.status_code
            print json.dumps(response.json(), indent=2)
        else:
            print "Imported cover", cover["title"], response.status_code

    def _import_covers(env, host, port, csv_file):
        covers = _read_csv_file(csv_file)
        for cover in covers:
            _import_cover(env, host, port, cover)
